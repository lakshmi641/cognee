from .upload import router as upload_router
from .cognify import router as cognify_router
from .search import router as search_router
from .chat import router as chat_router
from .datasets import router as datasets_router
from .auth_router import router as auth_router
try:
    from .agui import router as agui_router
except ImportError:
    agui_router = None

__all__ = ["upload_router", "cognify_router", "search_router", "chat_router", "datasets_router", "auth_router", "agui_router"]
