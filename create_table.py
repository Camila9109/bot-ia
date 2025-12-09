import boto3

def create_pasteleria_table():
    # Conecta con DynamoDB usando las credenciales que configuraste
    dynamodb = boto3.resource('dynamodb')
    table_name = 'PasteleriaBot'
    
    print(f"⏳ Creando tabla '{table_name}' en DynamoDB, por favor espera...")
    
    try:
        table = dynamodb.create_table(
            TableName=table_name,
            KeySchema=[
                {'AttributeName': 'PK', 'KeyType': 'HASH'},  # Partition Key (Ej: PEDIDO#123)
                {'AttributeName': 'SK', 'KeyType': 'RANGE'}  # Sort Key (Ej: METADATA)
            ],
            AttributeDefinitions=[
                {'AttributeName': 'PK', 'AttributeType': 'S'},
                {'AttributeName': 'SK', 'AttributeType': 'S'},
                {'AttributeName': 'GSI1PK', 'AttributeType': 'S'}, # Para índice secundario
                {'AttributeName': 'GSI1SK', 'AttributeType': 'S'}
            ],
            GlobalSecondaryIndexes=[
                {
                    'IndexName': 'GSI1', # Índice vital para consultas como "Dame pedidos PENDIENTES por FECHA"
                    'KeySchema': [
                        {'AttributeName': 'GSI1PK', 'KeyType': 'HASH'},
                        {'AttributeName': 'GSI1SK', 'KeyType': 'RANGE'}
                    ],
                    'Projection': {'ProjectionType': 'ALL'}
                }
            ],
            BillingMode='PAY_PER_REQUEST' # Modo On-Demand (Solo pagas si la usas, ideal para empezar)
        )
        
        # Esperar a que la tabla exista realmente (tarda unos segundos)
        table.wait_until_exists()
        print(f"✅ ¡Éxito! La tabla '{table.table_name}' ha sido creada correctamente.")
        print(f"ARN: {table.table_arn}")
        
    except Exception as e:
        # Si la tabla ya existe, captura el error
        if 'ResourceInUseException' in str(e):
            print(f"⚠️ La tabla '{table_name}' ya existe. No es necesario crearla de nuevo.")
        else:
            print(f"❌ Error creando tabla: {e}")

if __name__ == '__main__':
    create_pasteleria_table()
