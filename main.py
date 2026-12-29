
import sys

import sys

from fastapi import FastAPI
from pathlib import Path
from app.routes.voice import router as voice_router
from app.routes.websocket import router as websocket_router

# Ensure the project root is importable when this file is run directly.
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.routes.home import router as home_router  # type: ignore[reportMissingImports]

# Create FastAPI application
app = FastAPI(
    title="OjaVoice AI",
    description="Voice-powered business assistant",
    version="1.0.0"
)

# Register homepage routes
app.include_router(home_router)

# Register voice routes
app.include_router(voice_router)
app.include_router(websocket_router)