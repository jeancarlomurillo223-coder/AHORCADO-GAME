
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', include('juego.urls')),

    path('cuentas/', include('cuentas.urls')),

    path('estadisticas/', include('estadisticas.urls')),
]
