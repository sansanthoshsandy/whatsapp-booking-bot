from fastapi import FastAPI, Request
from fastapi.responses import Response
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client
import json


# ================== TWILIO CONFIG ==================
ACCOUNT_SID = " add"
AUTH_TOKEN = "add "
TEMPLATE_SID ="add "

TWILIO_WHATSAPP_NUMBER = "whatsapp:+14155238886"  # Twilio Sandbox / Approved number

client = Client(ACCOUNT_SID, AUTH_TOKEN)
# ==================================================

app = FastAPI()

# -------------------------
# Temporary in-memory storage
# -------------------------
user_sessions = {}

services = {
    "1": "House Cleaning",
    "2": "Labour Services",
    "3": "Tank Cleaning",
    "4": "House Shifting",
    "5": "Transport",
    "6": "Construction",
    "7": "Painting"
}


@app.get("/")
async def root():
    return {"status": "WhatsApp Booking Bot Running"}


@app.post("/whatsapp")
async def whatsapp_webhook(request: Request):
    form = await request.form()
    from_number = form.get("From")   # whatsapp:+91xxxxxxxxxx
    message = form.get("Body", "").strip()

    print("FROM:", from_number)
    print("MSG:", message)

    # Initialize user session
    if from_number not in user_sessions:
        user_sessions[from_number] = {"step": "service"}

    session = user_sessions[from_number]
    step = session["step"]

    resp = MessagingResponse()
    reply = resp.message()

    # -------------------------
    # STEP 1: Service selection
    # -------------------------
    if step == "service":
        reply.body(
            "👷‍♂️ *Santhosh All Work Services*\n\n"
            "Please choose a service:\n"
            "1️⃣ House Cleaning\n"
            "2️⃣ Labour Services\n"
            "3️⃣ Tank Cleaning\n"
            "4️⃣ House Shifting\n"
            "5️⃣ Transport\n"
            "6️⃣ Construction\n"
            "7️⃣ Painting\n\n"
            "Reply with service number (1–7)"
        )
        session["step"] = "service_choice"

    # -------------------------
    # STEP 2: Capture service
    # -------------------------
    elif step == "service_choice":
        if message not in services:
            reply.body("❌ Invalid option. Please reply with number 1–7.")
        else:
            session["service"] = services[message]
            session["step"] = "name"
            reply.body(
                f"✅ Service selected: *{services[message]}*\n\n"
                "Please enter your *Name*"
            )

    # -------------------------
    # STEP 3: Name
    # -------------------------
    elif step == "name":
        session["name"] = message
        session["step"] = "address"
        reply.body("📍 Please enter your *Address*")

    # -------------------------
    # STEP 4: Address
    # -------------------------
    elif step == "address":
        session["address"] = message
        session["step"] = "date"
        reply.body("📅 Enter *preferred service date* (DD-MM-YYYY)")

    # -------------------------
    # STEP 5: Date
    # -------------------------
    elif step == "date":
        session["date"] = message
        session["step"] = "phone"
        reply.body("📞 Please enter your *contact number*")

    # -------------------------
    # STEP 6: Phone number + CONFIRM
    # -------------------------
    elif step == "phone":
        session["phone"] = message
        session["step"] = "confirmed"

        # Instant WhatsApp reply
        reply.body(
            "✅ *Booking Confirmed!*\n\n"
            f"👤 Name: {session['name']}\n"
            f"🛠 Service: {session['service']}\n"
            f"📍 Address: {session['address']}\n"
            f"📅 Date: {session['date']}\n"
            f"📞 Phone: {session['phone']}\n\n"
            "📍 Location: Vellore\n\n"
            "Our team will contact you shortly 🙏"
        )

        # 🔥 SEND OFFICIAL WHATSAPP TEMPLATE
        send_booking_template(from_number, session)

        print("📒 BOOKING DATA:", session)

        # Clear session
        del user_sessions[from_number]

    return Response(content=str(resp), media_type="application/xml")


# -------------------------
# TEMPLATE SENDER FUNCTION
# -------------------------
def send_booking_template(to_number, session):
    variables = {
        "1": session["name"],
        "2": session["service"],
        "3": session["date"],
        "4": session["address"],
        "5": session["phone"]
    }

    client.messages.create(
        from_=TWILIO_WHATSAPP_NUMBER,
        to=to_number,
        content_sid=TEMPLATE_SID,
        content_variables=json.dumps(variables)  # ✅ MUST be JSON string
    )

    print("✅ WhatsApp TEMPLATE sent successfully")