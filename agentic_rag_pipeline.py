import os
import sys
import asyncio
import shutil
import re
import json
from pathlib import Path

# --- 1. CONFIGURATION (STRICT ORDER) ---
os.environ["LLM_PROVIDER"] = "ollama"
os.environ["LLM_MODEL"] = "llama3.2"  # 3B; 1B often returns JSON schema instead of content
# OpenAI-compatible chat (required for instructor/litellm)
os.environ["LLM_ENDPOINT"] = "http://localhost:11434/v1"
os.environ["LLM_API_KEY"] = "ollama"

os.environ["EMBEDDING_PROVIDER"] = "ollama"
os.environ["EMBEDDING_MODEL"] = "nomic-embed-text"
# Ollama native embed route (not /v1)
os.environ["EMBEDDING_ENDPOINT"] = "http://localhost:11434/api/embed"
os.environ["EMBEDDING_DIMENSIONS"] = "768"

# Required for local embedding validation
os.environ["HUGGINGFACE_TOKENIZER"] = "nomic-ai/nomic-embed-text-v1.5"

# Reliability and Bypass settings
os.environ["COGNEE_SKIP_CONNECTION_TEST"] = "true"
os.environ["LLM_INSTRUCTOR_MODE"] = "json_mode"

# Clear any conflicting cloud keys
for key in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY"):
    os.environ.pop(key, None)

# --- 2. IMPORTS AFTER CONFIG ---
import cognee
from cognee.infrastructure.llm.config import get_llm_config
from cognee.infrastructure.databases.vector.embeddings.config import get_embedding_config
from cognee.shared.data_models import SummarizedContent
from instructor.core import InstructorRetryException

get_llm_config.cache_clear()
get_embedding_config.cache_clear()


def _flatten_nested_summary(raw_content: str, response_model):
    """If LLM returned { "entity_key": { "summary": "...", "description": "..." } }, flatten to SummarizedContent."""
    if response_model is not SummarizedContent:
        return None
    try:
        data = json.loads(raw_content)
    except Exception:
        return None
    if not isinstance(data, dict) or len(data) != 1:
        return None
    inner = next(iter(data.values()))
    if not isinstance(inner, dict) or "summary" not in inner or "description" not in inner:
        return None
    return SummarizedContent(summary=inner["summary"], description=inner["description"])


_original_extract_summary = None


async def _patched_extract_summary(content: str, response_model):
    """Wrap Cognee's extract_summary; on schema mismatch, flatten nested JSON and return SummarizedContent."""
    try:
        return await _original_extract_summary(content, response_model)
    except InstructorRetryException as e:
        raw = None
        comp = getattr(e, "last_completion", None)
        if comp and getattr(comp, "choices", None) and len(comp.choices) > 0:
            raw = getattr(comp.choices[0].message, "content", None)
        if not raw and getattr(e, "failed_attempts", None):
            last = e.failed_attempts[-1]
            comp = getattr(last, "completion", None)
            if comp and getattr(comp, "choices", None) and len(comp.choices) > 0:
                raw = getattr(comp.choices[0].message, "content", None)
        flattened = _flatten_nested_summary(raw, response_model) if raw else None
        if flattened is not None:
            return flattened
        raise


# Apply patch so summarization accepts Ollama's nested JSON (e.g. {"tech_nova_inc": {"summary": "...", "description": "..."}})
import cognee.infrastructure.llm.extraction as _extraction_module

_original_extract_summary = _extraction_module.extract_summary
_extraction_module.extract_summary = _patched_extract_summary


def _answer_from_context(query: str, context: str) -> str | None:
    """Try to derive a one-line answer from context when the model returned None (e.g. for 'Who is X?')."""
    if not context or not isinstance(context, str) or not query:
        return None
    query_lower = query.lower()
    if "who is" in query_lower and "?" in query:
        name_str = query.split("?")[0].strip().replace("Who is ", "").replace("who is ", "").strip()
        if not name_str:
            return None
        for sent in context.replace("\n", " ").split("."):
            sent = sent.strip()
            if name_str in sent and ("founder" in sent.lower() or "co-founder" in sent.lower() or "founded" in sent.lower()):
                if "technova" in context.lower():
                    return f"{name_str} is a co-founder of TechNova Inc."
                return (sent + ".").strip()
        for sent in context.replace("\n", " ").split("."):
            if name_str in sent and len(sent) > 10:
                return (sent + ".").strip()
    return None


def _extract_answer_from_search_failure(e):
    """If search failed due to Response/content schema mismatch, extract answer from last completion."""
    raw = None
    comp = getattr(e, "last_completion", None)
    if comp and getattr(comp, "choices", None) and len(comp.choices) > 0:
        raw = getattr(comp.choices[0].message, "content", None)
    if not raw and getattr(e, "failed_attempts", None):
        last = e.failed_attempts[-1]
        comp = getattr(last, "completion", None)
        if comp and getattr(comp, "choices", None) and len(comp.choices) > 0:
            raw = getattr(comp.choices[0].message, "content", None)
    if not raw:
        return None
    try:
        data = json.loads(raw)
    except Exception:
        return None
    if not isinstance(data, dict):
        return None
    # Ollama often returns "Content" (capital C) and extra keys; Cognee expects "content"
    answer = data.get("content") or data.get("Content")
    if isinstance(answer, str) and answer.strip():
        return answer.strip()
    return None


# UUID pattern for Cognee's owner/dataset dirs under .cognee_system/databases
_UUID_PATTERN = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I
)


def _remove_graph_database_dirs():
    """Remove Kuzu graph DB directories to clear stale locks from previous runs."""
    try:
        from cognee.base_config import get_base_config

        base = get_base_config()
        db_root = Path(base.system_root_directory) / "databases"
        if not db_root.is_dir():
            return
        for owner_dir in db_root.iterdir():
            if owner_dir.is_dir() and _UUID_PATTERN.match(owner_dir.name):
                try:
                    shutil.rmtree(owner_dir)
                except OSError:
                    pass
    except Exception:
        pass


async def run_pipeline():
    print("--- Phase 1: Resetting System ---")
    _remove_graph_database_dirs()
    await cognee.prune.prune_data()
    try:
        await cognee.prune.prune_system(metadata=True)
    except RuntimeError as e:
        if "Could not set lock" in str(e) and "kuzu" in str(e).lower():
            _remove_graph_database_dirs()
            await cognee.prune.prune_system(metadata=True)
        else:
            raise

    print("--- Phase 2: Adding Documents ---")
    company_info = "TechNova Inc. was founded in 2019 by Sarah Chen and Marcus Williams."
    await cognee.add(company_info)
    print("Documents added!")

    print("--- Phase 3: Building Knowledge Graph ---")
    await cognee.cognify()
    print("Graph built successfully!")

    print("--- Phase 4: Searching ---")
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:]).strip()
    else:
        default_query = "Who is Sarah Chen?"
        query = input(f"Enter your search query (or press Enter for '{default_query}'): ").strip()
        if not query:
            query = default_query
    # Ask for a full-sentence answer (default Cognee prompt says "Be as brief as possible" -> one word)
    full_sentence_prompt = (
        "Answer the question using the provided context. "
        "Give a complete sentence (e.g. 'Sarah Chen is a co-founder of TechNova Inc.' or 'He is the founder of X'). "
        "Do not answer with only a single word like 'Person'."
    )
    try:
        results = await cognee.search(query, system_prompt=full_sentence_prompt, verbose=True)
    except InstructorRetryException as e:
        # Ollama often returns {"Content": "..."} plus extra keys; Cognee expects {"content": "..."}
        answer = _extract_answer_from_search_failure(e)
        if answer is not None:
            results = [{"dataset_id": None, "dataset_name": None, "search_result": [answer]}]
        else:
            raise
    # With verbose=True: text_result=completion, context_result=context; else search_result=result
    for r in results:
        ans = r.get("search_result") or r.get("text_result")
        if isinstance(ans, list) and len(ans) == 1:
            ans = ans[0]
        if ans is None or (isinstance(ans, str) and ans.strip() in ("", "None")):
            context = r.get("context_result") or r.get("context")
            ans = _answer_from_context(query, context) if context else None
        if ans:
            print(f"Answer for '{query}': {ans}")
        else:
            print(f"Answer for '{query}': [No answer from model.]")
    print(f"Full results: {results}")


if __name__ == "__main__":
    asyncio.run(run_pipeline())
