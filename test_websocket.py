from fastapi.testclient import TestClient

from main import app


client = TestClient(app)

with client.websocket_connect("/ws") as websocket:

    # Simulate a new Twilio call
    websocket.send_json({
        "type": "setup",
        "callSid": "TEST_CALL_123"
    })

    # Simulate customer speech
    websocket.send_json({
        "type": "prompt",
        "voicePrompt": "Hello",
        "last": True
    })

    # Receive OjaVoice AI response
    response = websocket.receive_json()

    print("Customer: Hello")
    print("OjaVoice AI:", response["token"])