# Run LiteLLM proxy (Gemini chat + embeddings) on port 4000.
# Use the backend venv and python -m litellm to avoid "Fatal error in launcher" from wrong Python.
# Set LITELLM_API_KEY in .env or here; this script loads .env if python-dotenv is available.

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (Test-Path ".\.venv\Scripts\Activate.ps1") {
    . .\.venv\Scripts\Activate.ps1
}

# Load .env (so LITELLM_API_KEY is set) then run LiteLLM
Write-Host "Starting LiteLLM on http://localhost:4000 (config: litellm_config.yaml). Press Ctrl+C to stop."
python -c "
from dotenv import load_dotenv
load_dotenv()
import os
os.environ.pop('DATABASE_URL', None)
import subprocess, sys
sys.exit(subprocess.call([sys.executable, '-m', 'litellm.proxy.proxy_cli', '--config', 'litellm_config.yaml', '--port', '4000']))
"
