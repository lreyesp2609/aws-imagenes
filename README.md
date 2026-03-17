
<img width="1919" height="1029" alt="Captura de pantalla 2026-03-16 203103" src="https://github.com/user-attachments/assets/d72a4c93-b667-4dfb-bb33-2dd70ee3c700" />
<img width="1919" height="1030" alt="Captura de pantalla 2026-03-16 202900" src="https://github.com/user-attachments/assets/8305ef74-b88d-4e59-ae51-151e56718e36" />
<img width="1919" height="1026" alt="Captura de pantalla 2026-03-16 202729" src="https://github.com/user-attachments/assets/08f32290-9a9b-4d19-bbb0-c12d5748bdf4" />
<img width="1919" height="1028" alt="Captura de pantalla 2026-03-16 202718" src="https://github.com/user-attachments/assets/8674f877-e658-4a39-90c4-dd967f9aa387" />
<img width="1919" height="1032" alt="Captura de pantalla 2026-03-16 202650" src="https://github.com/user-attachments/assets/0134ad07-e0ce-4eb0-8742-324d8e1c3634" />
<img width="1919" height="746" alt="Captura de pantalla 2026-03-16 202406" src="https://github.com/user-attachments/assets/4970f6de-7a14-4593-8435-988fdb3f7110" />

Catálogo de Imágenes con IA
Descripción
Sistema web que permite subir imágenes, clasificarlas automáticamente usando inteligencia artificial y visualizar los resultados. El sistema utiliza AWS S3 para almacenamiento, una función Lambda con Amazon Nova Lite (Bedrock) para clasificación, y un backend Django desplegado en Elastic Beanstalk.

Arquitectura
El flujo del sistema es el siguiente: el usuario sube una imagen desde la interfaz web, Django recibe el archivo y lo sube al bucket S3 catalogo-imagenes-bucket, el trigger de S3 activa automáticamente la función Lambda mi-bucket-imagenes, la Lambda descarga la imagen y la envía a Amazon Nova Lite via Bedrock para clasificarla, Nova Lite devuelve el tipo detectado y una descripción en español, finalmente la Lambda hace un POST a la API REST de Django para guardar los resultados, y el usuario puede ver la imagen clasificada en el índice web.

Parte 1: Backend Django
Tecnologías usadas

Python 3.12
Django 5.1.7
Django REST Framework 3.16.1
Gunicorn
Whitenoise
Boto3

Aplicación catalogo
Se creó una aplicación llamada catalogo con el modelo Imagen que contiene los campos nombre, tipo_detectado, descripcion, archivo y creado_en.
API REST
El backend expone los siguientes endpoints via Django REST Framework. GET /api/imagenes/ lista todas las imágenes. POST /api/imagenes/ crea un nuevo registro, este endpoint es el que usa la Lambda. GET /api/imagenes/id/ devuelve el detalle de una imagen. PUT /api/imagenes/id/ edita un registro. DELETE /api/imagenes/id/ elimina un registro.
Admin Django
Se habilitó el panel de administración en /admin/ con filtros por tipo_detectado y búsqueda por nombre y descripcion.
Despliegue en Elastic Beanstalk
La aplicación fue desplegada en AWS Elastic Beanstalk con Python 3.12 en Amazon Linux 2023. La URL del entorno es catalogo-env.eba-ntv2xwuk.us-east-1.elasticbeanstalk.com. Se configuró un Procfile para Gunicorn y un archivo .ebextensions/django.config con las variables de entorno y migraciones automáticas.

Parte 2: Función Lambda
Nombre de la función
mi-bucket-imagenes
Funcionamiento
La función Lambda se activa automáticamente cuando se sube un archivo al bucket S3 catalogo-imagenes-bucket. Descarga la imagen desde S3, la envía a Amazon Nova Lite via Bedrock usando la API converse, extrae el tipo detectado y la descripción del JSON que devuelve el modelo, y hace un POST a la API REST de Django para guardar los resultados.
Modelo de IA utilizado
Se utilizó Amazon Nova Lite (amazon.nova-lite-v1:0) via Amazon Bedrock. Este modelo soporta visión de imágenes, no requiere aprobación previa, está disponible en us-east-1 y es parte del free tier de AWS.
Tipos de imagen detectados
El modelo puede clasificar imágenes en las siguientes categorías: Documento, Foto, Factura, Certificado, Captura de pantalla y Otro.
Permisos IAM del rol de Lambda
El rol mi-bucket-imagenes-role-91civjnp tiene las siguientes políticas: AmazonS3FullAccess, AmazonBedrockFullAccess y AWSLambdaBasicExecutionRole.
Variables de entorno
BUCKET_NAME con valor catalogo-imagenes-bucket y DJANGO_API_URL con la URL del backend de Elastic Beanstalk.

Parte 3: Integración
Interfaz web
Se desarrolló una interfaz minimalista en HTML y CSS puro sin frameworks externos. Permite seleccionar y subir una imagen directamente desde el navegador. Muestra el total de imágenes procesadas y los tipos detectados. Lista todas las imágenes con su thumbnail, tipo, descripción completa, enlace y fecha. Incluye un modal para ver la imagen en tamaño completo haciendo click en el thumbnail.
Flujo de subida
El usuario selecciona una imagen y hace click en Subir. Django sube la imagen al bucket S3. El trigger S3 activa la Lambda automáticamente. Nova Lite clasifica la imagen en segundos. La Lambda guarda los resultados en Django via API REST. Al recargar la página aparece la imagen clasificada con su descripción.

Configuración del Bucket S3
El bucket catalogo-imagenes-bucket tiene el acceso público habilitado para visualizar las imágenes desde el frontend. La configuración CORS permite GET, PUT y POST desde cualquier origen. El trigger de eventos está configurado para el evento ObjectCreated:Put apuntando a la función Lambda.

URLs del sistema
La interfaz principal está en catalogo-env.eba-ntv2xwuk.us-east-1.elasticbeanstalk.com. La API REST está en catalogo-env.eba-ntv2xwuk.us-east-1.elasticbeanstalk.com/api/imagenes/. El panel de administración está en catalogo-env.eba-ntv2xwuk.us-east-1.elasticbeanstalk.com/admin/.
