import asyncio
import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.ai_service import stream_ai_response

router = APIRouter()


async def send_streamed_response(websocket: WebSocket, caller_text: str):
    """Streams chunks from ai_service to Twilio ConversationRelay."""
    try:
        async for chunk_text in stream_ai_response(caller_text):
            if chunk_text:
                await websocket.send_json({
                    "type": "text",
                    "token": chunk_text,
                    "last": False,
                })

        # Signal to Twilio that the response is complete
        await websocket.send_json({
            "type": "text",
            "token": "",
            "last": True,
        })

    except asyncio.CancelledError:
        print("Stream cancelled due to caller interruption.")
        raise
    except Exception as e:
        print(f"Error while streaming AI response: {e}")
        await websocket.send_json({
            "type": "text",
            "token": "Sorry, I had a quick hiccup. Could you repeat that?",
            "last": True,
        })


@router.websocket("/ws")
async def voice_websocket(websocket: WebSocket):
    await websocket.accept()
    call_sid = None
    active_task: asyncio.Task | None = None

    print("WebSocket connection established")

    try:
        while True:
            raw_message = await websocket.receive_text()

            try:
                message = json.loads(raw_message)
            except json.JSONDecodeError:
                print("Invalid JSON received, ignoring message")
                continue

            message_type = message.get("type")

            # Handle a new call
            if message_type == "setup":
                call_sid = message.get("callSid")
                print(f"Call connected: {call_sid}")

            # Handle caller speech
            elif message_type == "prompt":
                caller_text = message.get("voicePrompt", "").strip()
                if message.get("last", False) and caller_text:
                    print(f"Owner said: {caller_text}")

                    # Cancel any previous unfinished response
                    if active_task and not active_task.done():
                        active_task.cancel()

                    # Run in the background so the loop can still receive interrupts
                    active_task = asyncio.create_task(
                        send_streamed_response(websocket, caller_text)
                    )

            # Handle barge-in interruptions
            elif message_type == "interrupt":
                print("Owner interrupted the assistant")
                if active_task and not active_task.done():
                    active_task.cancel()

            # Handle Twilio errors
            elif message_type == "error":
                print("Twilio error:", message.get("description"))

    except WebSocketDisconnect:
        if active_task and not active_task.done():
            active_task.cancel()
        print(f"Call disconnected: {call_sid}")
