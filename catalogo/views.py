import boto3
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib import messages
from rest_framework import viewsets
from .models import Imagen
from .serializers import ImagenSerializer
from datetime import datetime


# ── API REST (para la Lambda) ─────────────────────────────────────────────────

class ImagenViewSet(viewsets.ModelViewSet):
    queryset         = Imagen.objects.all()
    serializer_class = ImagenSerializer


# ── SUBIR IMAGEN A S3 ─────────────────────────────────────────────────────────

def subir_imagen(request):
    if request.method == 'POST' and request.FILES.get('imagen'):

        archivo = request.FILES['imagen']

        # Generamos nombre único con timestamp
        timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_s3  = f"imagenes/{timestamp}_{archivo.name}"

        try:
            # Subimos a S3
            s3 = boto3.client(
                's3',
                region_name          = settings.AWS_REGION,
                aws_access_key_id    = settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key= settings.AWS_SECRET_ACCESS_KEY
            )

            s3.upload_fileobj(
                archivo,
                settings.AWS_BUCKET_NAME,
                nombre_s3,
                ExtraArgs={'ContentType': archivo.content_type}
            )

            messages.success(request, f'✅ Imagen "{archivo.name}" subida correctamente. Siendo analizada por IA...')

        except Exception as e:
            messages.error(request, f'❌ Error al subir: {str(e)}')

    return redirect('index')


# ── INDEX ─────────────────────────────────────────────────────────────────────

def index(request):
    imagenes = Imagen.objects.all()
    return render(request, 'catalogo/index.html', {'imagenes': imagenes})