from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'imagenes', views.ImagenViewSet)

urlpatterns = [
    path('',       views.index,        name='index'),
    path('subir/', views.subir_imagen, name='subir_imagen'),
    path('api/',   include(router.urls)),
]