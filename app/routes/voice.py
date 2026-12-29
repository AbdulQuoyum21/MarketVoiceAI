import os

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from twilio.twiml.voice_response import Connect, VoiceResponse

load_dotenv()

router = APIRouter()


@router.post("/voice")
async def incoming_call():

    websocket_url = os.getenv("WEBSOCKET_URL")

    if not websocket_url:
        raise HTTPException(
            status_code=500,
            detail="WebSocket URL is not configured."
        )

    response = VoiceResponse()

    connect = Connect()

    connect.conversation_relay(
        url=websocket_url,
        welcome_greeting=(
            "Welcome to OjaVoice AI. "
            "Your voice-powered business assistant. "
            "How can we help you today?"
        )
    )

    response.append(connect)

    return Response(
        content=str(response),
        media_type="application/xml"
    )