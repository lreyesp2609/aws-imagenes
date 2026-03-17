from django.db import models

class Imagen(models.Model):

    TIPOS = [
        ('Documento',          'Documento'),
        ('Foto',               'Foto'),
        ('Factura',            'Factura'),
        ('Certificado',        'Certificado'),
        ('Captura de pantalla','Captura de pantalla'),
        ('Otro',               'Otro'),
    ]

    nombre          = models.CharField(max_length=255)
    tipo_detectado  = models.CharField(max_length=50, choices=TIPOS, default='Foto')
    descripcion     = models.TextField(blank=True)
    archivo         = models.URLField(max_length=500)  # guardamos la URL de S3
    creado_en       = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} ({self.tipo_detectado})"

    class Meta:
        ordering = ['-creado_en']  # los más recientes primero
        verbose_name = 'Imagen'
        verbose_name_plural = 'Imágenes'