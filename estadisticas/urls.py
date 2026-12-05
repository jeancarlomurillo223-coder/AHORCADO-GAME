
from django.urls import path

from estadisticas import views

app_name = 'estadisticas'

urlpatterns = [
    path('', views.resumen, name='resumen'),
]
