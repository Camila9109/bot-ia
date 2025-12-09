from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from bot_logic_gemini import analizar_mensaje_con_gemini, guardar_pedido
import os

app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def bot():
    # 1. Twilio envía los datos en un form (no JSON)
    mensaje_usuario = request.values.get('Body', '').lower()
    numero_usuario = request.values.get('From', '')
    
    print(f"📩 Mensaje de {numero_usuario}: {mensaje_usuario}")
    
    # 2. Tu Cerebro (Gemini + DynamoDB)
    # Si el mensaje es muy corto, ignoramos para ahorrar IA
    resp = MessagingResponse()
    msg = resp.message()
    
    if len(mensaje_usuario) > 5:
        try:
            datos_pedido = analizar_mensaje_con_gemini(mensaje_usuario)
            
            if datos_pedido:
                id_pedido = guardar_pedido(datos_pedido)
                # Respuesta exitosa
                msg.body(f"✅ ¡Listo! Pedido guardado con ID: {id_pedido}\n\n"
                         f"🎂 *Resumen:* {datos_pedido.get('resumen_pedido')}\n"
                         f"📅 *Entrega:* {datos_pedido.get('fecha_entrega_iso')}\n"
                         f"💰 *Saldo:* ${datos_pedido.get('saldo_pendiente')}")
            else:
                msg.body("🤔 No entendí el pedido. Intenta decir algo como: 'Torta de chocolate para el sábado de 80 mil'")
                
        except Exception as e:
            print(f"Error: {e}")
            msg.body("⚠️ Ocurrió un error procesando tu pedido.")
    else:
        msg.body("Hola! 👋 Soy tu asistente de pastelería. Envíame los detalles del pedido.")

    return str(resp)

if __name__ == '__main__':
    app.run(port=5000, debug=True)
