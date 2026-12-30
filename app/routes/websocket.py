import json

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.ai_service import generate_ai_response, generate_local_response

router = APIRouter()


@router.websocket("/ws")
async def voice_websocket(websocket: WebSocket):

    await websocket.accept()

    call_sid = None

    print("WebSocket connection established")

    try:
        while True:

            raw_message = await websocket.receive_text()

            message = json.loads(raw_message)

            message_type = message.get("type")

            # Handle a new call
            if message_type == "setup":

                call_sid = message.get("callSid")

                print(f"Call connected: {call_sid}")

            # Handle customer speech
            elif message_type == "prompt":

                if message.get("last", True):

                    caller_text = message.get("voicePrompt", "")

                    print(f"Customer said: {caller_text}")

                    # Generate a local response
                    ai_response = generate_ai_response(caller_text)

                    print(f"OjaVoice AI: {ai_response}")

                    # Send response back to Twilio
                    await websocket.send_json({
                        "type": "text",
                        "token": ai_response,
                        "last": True
                    })

            # Handle interruptions
            elif message_type == "interrupt":

                print("Customer interrupted the assistant")

            # Handle errors
            elif message_type == "error":

                print("Twilio error:", message.get("description"))

    except WebSocketDisconnect:

        print(f"Call disconnected: {call_sid}")

    except json.JSONDecodeError:

        print("Invalid JSON received")