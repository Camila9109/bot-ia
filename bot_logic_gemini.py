import os
import json
import uuid
import boto3
from datetime import datetime
import google.generativeai as genai

# --- CONFIGURACIÓN ---
# Pega tu API Key de Google AI Studio aquí
GOOGLE_API_KEY = "AIzaSyB-owyoMzgzJL2QgW_pZfxN2JIi2Q_XByA" 

genai.configure(api_key=GOOGLE_API_KEY)

# Configurar el modelo (Gemini 1.5 Flash es rápido y barato)
model = genai.GenerativeModel(
    model_name='gemini-2.5-flash',
    generation_config={"response_mime_type": "application/json"} # Forzar JSON nativo
)

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('PasteleriaBot')

def analizar_mensaje_con_gemini(mensaje_usuario):
    """
    Usa Google Gemini para entender el pedido y volverlo JSON.
    """
    print(f"🧠 Analizando mensaje con Gemini: '{mensaje_usuario}'...")
    
    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    
    prompt = f"""
    Actúa como un sistema de pedidos para una pastelería.
    Extrae la información de este mensaje de WhatsApp: "{mensaje_usuario}"
    
    Hoy es: {fecha_hoy}.
    
    Responde ÚNICAMENTE con un JSON con estos campos:
    {{
      "cliente_nombre": "Nombre del cliente o Desconocido",
      "resumen_pedido": "Descripción corta del producto",
      "fecha_entrega_iso": "Fecha en formato ISO 8601 (YYYY-MM-DDTHH:MM:SS) si se menciona, sino null",
      "valor_total": 0 (número entero, sin puntos),
      "abono": 0 (número entero),
      "saldo_pendiente": 0 (cálculo: total - abono)
    }}
    """

    try:
        response = model.generate_content(prompt)
        # Gemini a veces devuelve texto extra, pero con response_mime_type suele ser limpio
        return json.loads(response.text)
    except Exception as e:
        print(f"Error parseando respuesta de Gemini: {e}")
        return None

def guardar_pedido(datos_pedido):
    """
    Guarda el JSON en DynamoDB.
    """
    if not datos_pedido:
        return None
        
    id_pedido = str(uuid.uuid4())[:8]
    
    # Limpieza de datos nulos para DynamoDB
    if not datos_pedido.get('fecha_entrega_iso'):
        datos_pedido['fecha_entrega_iso'] = datetime.now().isoformat()
        
    item = {
        'PK': f"PEDIDO#{id_pedido}",
        'SK': 'METADATA',
        'GSI1PK': 'ESTADO#PENDIENTE',
        'GSI1SK': datos_pedido['fecha_entrega_iso'],
        'created_at': datetime.now().isoformat(),
        **datos_pedido
    }
    
    # Convertir a int para evitar errores de Decimal en Dynamo
    for k in ['valor_total', 'abono', 'saldo_pendiente']:
        if k in item and item[k] is not None:
            item[k] = int(item[k])

    print(f"💾 Guardando en DynamoDB: {item['PK']}")
    table.put_item(Item=item)
    return id_pedido

# --- PRUEBA ---
if __name__ == "__main__":
    mensaje = "Hola, anota un pedido para Maria el sábado a las 3pm. Es una torta de chocolate de 90 mil. Abonó 50 mil."
    
    datos = analizar_mensaje_con_gemini(mensaje)
    print("📊 Datos extraídos:", json.dumps(datos, indent=2))
    
    if datos:
        id_save = guardar_pedido(datos)
        print(f"✅ ¡Guardado en AWS con ID: {id_save}!")
