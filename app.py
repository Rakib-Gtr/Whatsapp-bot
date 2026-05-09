from flask import Flask, request
import requests
from openai import OpenAI

app = Flask(__name__)

VERIFY_TOKEN = "splitbot123"

PHONE_NUMBER_ID = "1096309423572245"
TOKEN = "EAAxY7jcIio4BRcHAeOxQFARS9wt0kzPM4DiKvMP9MuKHks5jpks9ZBY67ZAoMZA8RgJU37jmwLtjEjj5ZC7Xigr18XRf3ZBlWFHNMU5mLSXlnq34VGfVXZA2SlZA7UHFIeBI0CIVPxydnGM4WDYmjqSu0eEFsWJgFMioMAjVpseuSzRJlwXS6jYvPmzQ8I24e2E4VpNhh1ZCvQ5YEDC5NnIaoEsYVRQehUlNczyZCK9BbZCq8LZB4WSMf4j2JuDMsXkeiYyI9v7kR5bAfZBRXe3ZASZB0O"

# 🔑 OpenAI setup (PUT YOUR OPENAI KEY HERE)
client = OpenAI(api_key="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")


def get_ai_reply(user_text):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful WhatsApp assistant."},
            {"role": "user", "content": user_text}
        ]
    )
    return response.choices[0].message.content


def send_message(to, text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }

    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text}
    }

    requests.post(url, headers=headers, json=data)


@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")

        if mode == "subscribe" and token == VERIFY_TOKEN:
            return challenge, 200
        return "Verification failed", 403

    data = request.get_json()

    try:
        message = data["entry"][0]["changes"][0]["value"]["messages"][0]
        user_text = message["text"]["body"]
        sender = message["from"]

        # 🤖 AI RESPONSE
        ai_reply = get_ai_reply(user_text)

        send_message(sender, ai_reply)

    except:
        pass

    return "OK", 200


@app.route("/")
def home():
    return "AI WhatsApp Bot Running"


import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
