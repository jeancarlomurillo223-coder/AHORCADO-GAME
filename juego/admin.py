
from django.contrib import admin
from .models import Categoria, Palabra, Partida, Movimiento


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre')
    search_fields = ('nombre',)


@admin.register(Palabra)
class PalabraAdmin(admin.ModelAdmin):
    list_display = (
        'texto',
        'categoria',
        'dificultad',
        'activa'
    )
    list_filter = ('dificultad', 'categoria', 'activa')
    search_fields = ('texto',)
    list_editable = ('activa',)
    list_per_page = 25


@admin.register(Partida)
class PartidaAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'usuario',
        'dificultad',
        'estado',
        'puntaje',
        'errores'
    )
    list_filter = ('dificultad', 'estado')
    search_fields = ('usuario__username', 'id')
    readonly_fields = ('id', 'inicio_servidor')


@admin.register(Movimiento)
class MovimientoAdmin(admin.ModelAdmin):
    list_display = (
        'partida',
        'numero',
        'tipo',
        'aceptado',
        'creado_en'
    )
    list_filter = ('tipo', 'aceptado')
    search_fields = ('partida__usuario__username',)
    readonly_fields = ('creado_en',)
