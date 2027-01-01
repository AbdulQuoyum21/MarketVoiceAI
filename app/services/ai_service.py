import os
from collections.abc import AsyncGenerator

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.services.inventory_service import check_stock, get_low_stock_items, update_stock

# Load environment variables
load_dotenv()

# Get the Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY was not found in your .env file.")

# Create the Google Gen AI client
client = genai.Client(api_key=api_key)

SYSTEM_INSTRUCTION = (
    "You are OjaVoice AI, a concise, helpful voice-powered business assistant "
    "for small business owners in Nigeria. "
    "You help the owner log sales, track expenses, and manage inventory. "
    "Reply in 1 to 2 short, natural spoken sentences. "
    "Do not use markdown, bullet points, asterisks, or emojis. "
    "Never invent product prices or stock quantities."
)


def test_gemini_connection() -> int:
    """Check whether the Gemini API connection works."""
    return len(list(client.models.list()))


async def stream_ai_response(user_message: str) -> AsyncGenerator[str, None]:
    """Stream Gemini response chunks asynchronously for Twilio ConversationRelay."""
    stream = await client.aio.models.generate_content_stream(
        model="gemini-2.5-flash",
        contents=user_message,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.3,
            tools=[check_stock, get_low_stock_items, update_stock],
        ),
    )

    async for chunk in stream:
        if chunk.text:
            yield chunk.text


def generate_ai_response(user_message: str) -> str:
    """Non-streaming fallback for quick local testing."""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_message,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.3,
        ),
    )

    return response.text
