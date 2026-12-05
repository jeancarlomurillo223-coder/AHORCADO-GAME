import json

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import ensure_csrf_cookie

from juego.models import Partida

from juego.services.partidas import (
    crear_partida,
    obtener_estado,
    procesar_accion,
    abandonar_partida,
    PartidaTerminada,
    SecuenciaInvalida,
)


def respuesta_error(mensaje, codigo=400):
    return JsonResponse({
        'ok': False,
        'mensaje': mensaje
    }, status=codigo)


@ensure_csrf_cookie
def inicio(request):
    return render(request, 'juego/inicio.html')


@login_required
@ensure_csrf_cookie
def menu_juego(request):
    perfil = getattr(request.user, 'perfil', None)

    alias = (
        perfil.alias
        if perfil and perfil.alias
        else request.user.username
    )

    return render(
        request,
        'juego/menu.html',
        {'alias': alias}
    )


@login_required
@ensure_csrf_cookie
def instrucciones(request):
    return render(request, 'juego/instrucciones.html')


@login_required
@ensure_csrf_cookie
def seleccionar_dificultad(request):
    return render(request, 'juego/dificultad.html')


@login_required
@require_POST
def nueva_partida(request):
    try:
        if request.content_type == 'application/json':
            datos = json.loads(request.body or '{}')
        else:
            datos = request.POST

        dificultad = datos.get('dificultad', 'NORMAL')

        respuesta = crear_partida(
            request.user,
            dificultad
        )

        if request.content_type != 'application/json':
            return redirect(
                'juego:estado_partida',
                partida_id=respuesta['partida_id']
            )

        return JsonResponse({
            'ok': True,
            'partida': respuesta
        })

    except (ValueError, TypeError, json.JSONDecodeError) as error:
        return respuesta_error(str(error))

    except Exception:
        return respuesta_error(
            'No fue posible crear la partida.',
            500
        )


@login_required
@ensure_csrf_cookie
def tablero_partida(request, partida_id):
    try:
        partida = Partida.objects.get(
            id=partida_id,
            usuario=request.user
        )

        return render(
            request,
            'juego/partida.html',
            {
                'partida_id': partida.id,
                'dificultad': partida.dificultad,
            }
        )

    except Partida.DoesNotExist:
        return redirect('juego:menu')


@login_required
@require_GET
def estado_partida(request, partida_id):
    try:
        respuesta = obtener_estado(
            partida_id,
            request.user
        )

        return JsonResponse({
            'ok': True,
            'partida': respuesta
        })

    except Partida.DoesNotExist:
        return respuesta_error('Partida no encontrada.', 404)

    except Exception:
        return respuesta_error(
            'No fue posible consultar la partida.',
            500
        )


@login_required
@require_POST
def accion_partida(request, partida_id):
    try:
        datos = json.loads(request.body or '{}')

        numero = datos.get('numero')
        tipo = datos.get('tipo')
        contenido = datos.get('datos', {})

        respuesta = procesar_accion(
            partida_id,
            request.user,
            numero,
            tipo,
            contenido
        )

        return JsonResponse({
            'ok': True,
            'partida': respuesta
        })

    except Partida.DoesNotExist:
        return respuesta_error('Partida no encontrada.', 404)

    except PartidaTerminada as error:
        return respuesta_error(str(error), 409)

    except SecuenciaInvalida as error:
        return respuesta_error(str(error), 409)

    except (ValueError, TypeError, json.JSONDecodeError) as error:
        return respuesta_error(str(error))

    except Exception:
        return respuesta_error(
            'No fue posible procesar el movimiento.',
            500
        )


@login_required
@require_POST
def salir_partida(request, partida_id):
    try:
        respuesta = abandonar_partida(
            partida_id,
            request.user
        )

        return JsonResponse({
            'ok': True,
            'partida': respuesta
        })

    except Partida.DoesNotExist:
        return respuesta_error('Partida no encontrada.', 404)

    except Exception:
        return respuesta_error(
            'No fue posible abandonar la partida.',
            500
        )