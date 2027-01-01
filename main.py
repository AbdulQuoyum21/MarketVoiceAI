
from contextlib import asynccontextmanager
import os
import sys

import sys

from dotenv import load_dotenv
from fastapi.responses import HTMLResponse
from twilio.jwt.access_token import AccessToken
from twilio.jwt.access_token.grants import VoiceGrant
from fastapi import FastAPI
from pathlib import Path
from app.database.connection import Base, engine
from app.database.seed import seed_products
from app.routes.voice import router as voice_router
from app.routes.websocket import router as websocket_router

# Ensure the project root is importable when this file is run directly.
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.routes.home import router as home_router  # type: ignore[reportMissingImports]

load_dotenv()
  
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_products()
    yield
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


@app.get("/token")
async def get_browser_token():
    """Generates a short-lived token so your browser can call Twilio."""
    token = AccessToken(
        os.getenv("TWILIO_ACCOUNT_SID"),
        os.getenv("TWILIO_API_KEY_SID"),
        os.getenv("TWILIO_API_KEY_SECRET"),
        identity="marketvoice_owner"
    )
    voice_grant = VoiceGrant(
        outgoing_application_sid=os.getenv("TWILIO_TWIML_APP_SID"),
        incoming_allow=False
    )
    token.add_grant(voice_grant)
    return {"token": token.to_jwt()}


@app.get("/test", response_class=HTMLResponse)
async def browser_test_page():
    """Simple one-button page to talk to MarketVoice from your laptop."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
      <title>MarketVoice Browser Test</title>
      <script src="https://cdn.jsdelivr.net/npm/@twilio/voice-sdk@2.11.2/dist/twilio.min.js"></script>
    </head>
    <body style="font-family: sans-serif; max-width: 480px; margin: 60px auto; text-align: center;">
      <h2>MarketVoice Live Test</h2>
      <p id="status">Click Call to talk to your agent</p>
      <button id="callBtn" style="padding: 12px 24px; font-size: 16px; cursor: pointer;">Call MarketVoice</button>
      <button id="hangupBtn" style="padding: 12px 24px; font-size: 16px; cursor: pointer; display: none;">Hang Up</button>

      <script>
        let device;
        let activeCall;
        const statusEl = document.getElementById("status");
        const callBtn = document.getElementById("callBtn");
        const hangupBtn = document.getElementById("hangupBtn");

        callBtn.onclick = async () => {
          statusEl.textContent = "Connecting...";
          const res = await fetch("/token");
          const data = await res.json();

          device = new Twilio.Device(data.token, { logLevel: 1 });
          activeCall = await device.connect();

          callBtn.style.display = "none";
          hangupBtn.style.display = "inline-block";
          statusEl.textContent = "Connected! Speak into your mic.";

          activeCall.on("disconnect", () => {
            statusEl.textContent = "Call ended.";
            callBtn.style.display = "inline-block";
            hangupBtn.style.display = "none";
          });
        };

        hangupBtn.onclick = () => {
          if (activeCall) activeCall.disconnect();
        };
      </script>
    </body>
    </html>
    """
