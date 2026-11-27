
from fastapi import FastAPI, Request
from datetime import datetime

app = FastAPI(title="HamzaAI Message Backend")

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

    if key.get("fromMe"):
        return {"status": "ignored"}

    sender = key.get("remoteJid", "unknown")
    message = message_data.get("message", {})

    text = (
        message.get("conversation")
        or message.get("extendedTextMessage", {}).get("text")
        or "[Non-text message]"
    )

    print("\n========== NEW MESSAGE ==========")
    print("Event:", event)
    print("Sender:", sender)
    print("Message:", text)
    print("Time:", datetime.now())
    print("================================")

    return {
        "status": "received",
        "sender": sender,
        "message": text
    }
