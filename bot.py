from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

WHAPI_TOKEN = os.getenv("WHAPI_TOKEN")
INSTANCE_URL = os.getenv("INSTANCE_URL")  # https://gate.whapi.cloud/ID_INSTANCIA

def send_group_setting(group_id, mode):
    url = f"{INSTANCE_URL}/groups/{group_id}/settings"
    headers = {"Authorization": WHAPI_TOKEN}
    
    # mode = "open" o "closed"
    payload = {
        "send_messages": mode  # "all" = abierto / "admins" = cerrado
    }
    
    return requests.post(url, json=payload, headers=headers)


def send_message(to, text):
    url = f"{INSTANCE_URL}/messages/text"
    headers = {"Authorization": WHAPI_TOKEN}
    payload = {"to": to, "body": text}
    requests.post(url, json=payload, headers=headers)


@app.route("/", methods=["GET"])
def home():
    return "Bot WhatsApp activo."


@app.route("/", methods=["POST"])
def webhook():
    data = request.json

    try:
        msg = data["messages"][0]
        chat_id = msg["chatId"]
        text = msg["text"]["body"].lower()

        # Solo funciona en grupos (ID termina en @g.us)
        if "@g.us" not in chat_id:
            return jsonify({"status": "ignored"})

        # ========================
        # COMANDO: !open
        # ========================
        if text == "!open":
            send_group_setting(chat_id, "all")
            send_message(chat_id, "🔓 *Grupo abierto* — todos pueden enviar mensajes.")
        
        # ========================
        # COMANDO: !closed
        # ========================
        elif text == "!closed":
            send_group_setting(chat_id, "admins")
            send_message(chat_id, "🔒 *Grupo cerrado* — solo admins pueden enviar mensajes.")

    except Exception as e:
        print("Error:", e)

    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
