
from fastapi import APIRouter

# Create a router for homepage endpoints
router = APIRouter()


@router.get("/")
def home():
    return {
        "message": "Welcome to OjaVoice AI",
        "status": "Backend is running successfully"
    }


@router.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
