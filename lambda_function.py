import json
import boto3
import urllib.request
import urllib.parse
import os

# Clientes AWS
s3_client = boto3.client('s3')
bedrock_client = boto3.client('bedrock-runtime', region_name='us-east-1')

# Variables de entorno
BUCKET_NAME    = os.environ.get('BUCKET_NAME', '')
DJANGO_API_URL = os.environ.get('DJANGO_API_URL', '')


def clasificar_con_nova(bucket, s3_key):
    """
    Descarga imagen de S3 y la clasifica con Amazon Nova Lite via Bedrock
    """
    # 1. Descargamos la imagen desde S3
    print(f"Descargando: {bucket}/{s3_key}")
    response_s3 = s3_client.get_object(Bucket=bucket, Key=s3_key)
    imagen_bytes = response_s3['Body'].read()

    # 2. Detectamos el formato según extensión
    extension = s3_key.lower().split('.')[-1]
    if extension == 'jpg':
        extension = 'jpeg'
    if extension not in ['jpeg', 'png', 'gif', 'webp']:
        extension = 'jpeg'

    # 3. Llamamos a Nova Lite con la imagen en bytes directos
    response = bedrock_client.converse(
        modelId='amazon.nova-lite-v1:0',
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "image": {
                            "format": extension,
                            "source": {"bytes": imagen_bytes}
                        }
                    },
                    {
                        "text": """Analiza esta imagen y responde ÚNICAMENTE con un JSON así:
{
  "tipo_detectado": "Documento" o "Foto" o "Factura" o "Certificado" o "Captura de pantalla" o "Otro",
  "descripcion": "descripción breve en español de máximo 2 oraciones explicando qué se ve en la imagen"
}
Solo el JSON, nada más."""
                    }
                ]
            }
        ],
        inferenceConfig={"maxTokens": 300}
    )

    # 4. Parseamos la respuesta
    texto_respuesta = response['output']['message']['content'][0]['text'].strip()
    print(f"Nova respondió: {texto_respuesta}")

    # 5. Limpiamos por si viene con ```json
    if '```' in texto_respuesta:
        texto_respuesta = texto_respuesta.split('```')[1].replace('json', '').strip()

    # 6. Extraemos tipo y descripción
    resultado = json.loads(texto_respuesta)
    tipo_detectado = resultado.get('tipo_detectado', 'Foto')
    descripcion    = resultado.get('descripcion', 'Sin descripción.')

    return tipo_detectado, descripcion


def enviar_a_django(nombre, tipo_detectado, descripcion, s3_key):
    """
    POST a la API de Django para guardar el resultado
    """
    s3_url = f"https://{BUCKET_NAME}.s3.amazonaws.com/{s3_key}"

    datos = {
        "nombre":         nombre,
        "tipo_detectado": tipo_detectado,
        "descripcion":    descripcion,
        "archivo":        s3_url
    }

    print(f"Enviando a Django: {datos}")
    datos_json = json.dumps(datos).encode('utf-8')

    req = urllib.request.Request(
        DJANGO_API_URL,
        data=datos_json,
        headers={
            'Content-Type': 'application/json',
            'Content-Length': len(datos_json)
        },
        method='POST'
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            respuesta = json.loads(response.read().decode('utf-8'))
            print(f"Django respondió: {respuesta}")
            return respuesta
    except Exception as e:
        print(f"Error al llamar Django: {str(e)}")
        return {"error": str(e)}


# ── HANDLER PRINCIPAL ────────────────────────────────────────────────────────

def lambda_handler(event, context):

    print(f"Evento recibido: {json.dumps(event)}")

    try:
        # Obtenemos bucket y key del evento S3
        record  = event['Records'][0]['s3']
        bucket  = record['bucket']['name']
        s3_key  = urllib.parse.unquote_plus(record['object']['key'])
        nombre  = s3_key.split('/')[-1]

        print(f"Imagen recibida: {bucket}/{s3_key}")

        # 1. Clasificamos con Nova Lite via Bedrock
        tipo_detectado, descripcion = clasificar_con_nova(bucket, s3_key)

        # 2. Enviamos resultados a Django
        resultado_django = enviar_a_django(nombre, tipo_detectado, descripcion, s3_key)

        return {
            'statusCode': 200,
            'body': json.dumps({
                'archivo':         nombre,
                's3_key':          s3_key,
                'tipo_detectado':  tipo_detectado,
                'descripcion':     descripcion,
                'guardado_django': resultado_django
            })
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }