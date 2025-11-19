from flask import Flask, request, jsonify
import os
import requests

app = Flask(__name__)

WHAPI_TOKEN = os.getenv("WHAPI_TOKEN")
INSTANCE_URL = os.getenv("INSTANCE_URL")

def enviar_mensaje(numero, texto):
    url = f"{INSTANCE_URL}/messages/text"
    headers = {
        "Authorization": f"Bearer {WHAPI_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "to": numero,
        "body": texto
    }
    requests.post(url, json=data, headers=headers)

def cambiar_estado_grupo(grupo_id, estado):
    url = f"{INSTANCE_URL}/groups/{grupo_id}/settings"
    headers = {
        "Authorization": f"Bearer {WHAPI_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {"send_messages": estado}
    return requests.patch(url, json=data, headers=headers)

@app.route("/", methods=["GET"])
def home():
    return "Bot funcionando correctamente!"

# 🚨 ESTA ES LA RUTA QUE WHAPI NECESITA
@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.json

    try:
        mensaje = data["messages"][0]["body"]
        numero = data["messages"][0]["from"]
        grupo = data["messages"][0].get("chatId")  # ID DEL GRUPO

        if mensaje.lower() == "!open":
            cambiar_estado_grupo(grupo, True)
            enviar_mensaje(grupo, "🔓 Grupo abierto")

        elif mensaje.lower() == "!closed":
            cambiar_estado_grupo(grupo, False)
            enviar_mensaje(grupo, "🔒 Grupo cerrado")

    except:
        pass
    
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
