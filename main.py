
import os
from datetime import datetime, timezone

from fastapi import FastAPI, Request, HTTPException
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

app = FastAPI(title="HamzaAI Message Backend")

# Supabase connection
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


@app.get("/")
def home():
    return {
        "status": "online",
        "project": "HamzaAI",
        "message": "Backend is running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/webhook")
async def receive_webhook(request: Request):

    data = await request.json()

    event = data.get("event")
    message_data = data.get("data", {})

    key = message_data.get("key", {})

    # Ignore messages sent by your own WhatsApp
    if key.get("fromMe"):
        return {"status": "ignored"}

    sender = key.get("remoteJid", "unknown")

    # Extract message text
    message = message_data.get("message", {})

    text = (
        message.get("conversation")
        or message.get("extendedTextMessage", {}).get("text")
        or "[Non-text message]"
    )

    # Unique WhatsApp message ID
    message_id = key.get("id")

    print("\n========== NEW MESSAGE ==========")
    print("Event:", event)
    print("Sender:", sender)
    print("Message:", text)
    print("Time:", datetime.now(timezone.utc))
    print("================================")

    # Save message to Supabase
    try:
        record = {
            "sender": sender,
            "message": text,
            "status": "pending"
        }

        if message_id:
            record["message_id"] = message_id

        result = (
            supabase
            .table("whatsapp_messages")
            .insert(record)
            .execute()
        )

        print("SUPABASE: Message saved successfully!")

        return {
            "status": "received",
            "saved": True,
            "sender": sender,
            "message": text
        }

    except Exception as e:

        # Duplicate message ID or database error
        print("SUPABASE ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Message could not be saved"
        )
