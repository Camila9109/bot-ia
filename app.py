from flask import Flask, request, jsonify
from bot_logic_gemini import analizar_mensaje_con_gemini, guardar_pedido
import os

app = Flask(__name__)

# Token de verificación que tú inventas para seguridad (lo usaremos luego en Meta)
VERIFY_TOKEN = "HOLA_BEBE_TOKEN_SECRETO_123"

@app.route('/webhook', methods=['GET'])
def verificar_token():
    """
    Esto es solo para que Facebook verifique que el servidor es tuyo.
    Se ejecuta una sola vez cuando configuras el webhook.
    """
    mode = request.args.get('hub.mode')
    token = request.args.get('hub.verify_token')
    challenge = request.args.get('hub.challenge')

    if mode and token:
        if mode == 'subscribe' and token == VERIFY_TOKEN:
            print("WEBHOOK VERIFICADO ✅")
            return challenge, 200
        else:
            return 'Token incorrecto', 403
    return 'Hola, soy el bot', 200

@app.route('/webhook', methods=['POST'])
def recibir_mensaje():
    """
    Aquí llegan los mensajes reales de WhatsApp.
    """
    data = request.get_json()
    
    # Estructura compleja de WhatsApp (siempre es así)
    try:
        entry = data['entry'][0]
        changes = entry['changes'][0]
        value = changes['value']
        
        if 'messages' in value:
            mensaje_info = value['messages'][0]
            numero_usuario = mensaje_info['from'] # Quien escribe
            texto_usuario = mensaje_info['text']['body'] # Qué dice
            
            print(f"📩 Mensaje recibido de {numero_usuario}: {texto_usuario}")
            
            # --- AQUÍ LA MAGIA ---
            # 1. Analizamos con IA
            datos_pedido = analizar_mensaje_con_gemini(texto_usuario)
            
            if datos_pedido:
                # 2. Guardamos en AWS
                id_pedido = guardar_pedido(datos_pedido)
                print(f"✅ Pedido procesado y guardado: {id_pedido}")
                
                # (Aquí luego agregaremos código para RESPONDERLE al usuario por WhatsApp)
            
            return 'EVENTO RECIBIDO', 200
            
    except Exception as e:
        print(f"⚠️ Error procesando mensaje: {e}")
        return 'EVENTO RECIBIDO', 200 # Siempre responder 200 a Facebook para que no reintente

if __name__ == '__main__':
    # Correr en puerto 5000
    app.run(port=5000, debug=True)
