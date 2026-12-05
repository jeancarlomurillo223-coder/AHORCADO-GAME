from django.urls import path

from juego import views


app_name = 'juego'

urlpatterns = [
    path('', views.inicio, name='inicio'),

    path('menu/', views.menu_juego, name='menu'),

    path(
        'instrucciones/',
        views.instrucciones,
        name='instrucciones'
    ),

    path(
        'dificultad/',
        views.seleccionar_dificultad,
        name='dificultad'
    ),

    path(
        'partida/nueva/',
        views.nueva_partida,
        name='nueva_partida'
    ),

    path(
        'partida/<uuid:partida_id>/',
        views.tablero_partida,
        name='estado_partida'
    ),

    path(
        'api/partida/<uuid:partida_id>/estado/',
        views.estado_partida,
        name='api_estado_partida'
    ),

    path(
        'api/partida/<uuid:partida_id>/accion/',
        views.accion_partida,
        name='accion_partida'
    ),

    path(
        'api/partida/<uuid:partida_id>/abandonar/',
        views.salir_partida,
        name='salir_partida'
    ),
]