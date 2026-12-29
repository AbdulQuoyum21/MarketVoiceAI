import os

from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Get the API key
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OpenAI API key was not found.")

# Create the OpenAI client
client = OpenAI(api_key=api_key)


def test_openai_connection():
    """Check whether the OpenAI API connection works."""
    models = client.models.list()

    return len(models.data)
def generate_ai_response(user_message: str):
    """Generate an AI response to a customer's message."""

    response = client.responses.create(
        model="gpt-4o-mini",
        instructions=(
            "You are OjaVoice AI, a friendly voice-powered "
            "business assistant for African small businesses. "
            "Speak naturally, keep responses short, and be helpful. "
            "Never invent product prices or stock availability."
        ),
        input=user_message
    )

    return response.output_text
def generate_local_response(user_message: str):
    """Generate a temporary response without using an external AI API."""

    message = user_message.lower().strip()

    if any(word in message for word in ["hello", "hi", "hey"]):
        return (
            "Welcome to OjaVoice AI! "
            "How can I help you with your shopping today?"
        )

    elif "help" in message:
        return (
            "I can help you check product availability, "
            "ask about prices, place orders, and track purchases."
        )

    elif "price" in message:
        return (
            "Which product would you like to know the price of?"
        )

    elif "stock" in message or "available" in message:
        return (
            "Which product would you like me to check?"
        )

    elif "order" in message:
        return (
            "I can help you place an order. "
            "Which product would you like to buy?"
        )

    else:
        return (
            "I'm here to help with shopping and orders. "
            "Could you please tell me what you need?"
        )