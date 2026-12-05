
from django.urls import path
from . import views

app_name = "cuentas"

urlpatterns = [
    path("registro/", views.registro, name="registro"),
    path(
        "validar-registro/",
        views.validar_registro,
        name="validar_registro"
    ),
    path("login/", views.iniciar_sesion, name="login"),
    path("logout/", views.cerrar_sesion, name="logout"),
]
