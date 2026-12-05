
import random
import secrets

from django.db import transaction
from django.utils import timezone

from juego.models import Partida, Movimiento, Palabra
from juego.services.reglas import (
    CONFIGURACION_NIVELES,
    normalizar_texto,
    validar_letra,
    crear_mascara,
    palabra_completa,
    calcular_puntuacion,
)
from juego.services.selector_palabras import seleccionar_palabra


TOLERANCIA_RED = 2
MAX_RESPUESTAS_CACHE = 20


class PartidaTerminada(Exception):
    pass


class SecuenciaInvalida(Exception):
    pass


def _segundos_restantes(partida, ahora=None):
    ahora = ahora or timezone.now()

    limite = (
        partida.inicio_servidor.timestamp()
        + partida.limite_segundos
    )

    return max(0, int(limite - ahora.timestamp()))


def _configuracion(partida):
    return CONFIGURACION_NIVELES[partida.dificultad]


def _obtener_palabra(partida):
    palabra_id = partida.estado_juego.get('palabra_id')

    if not palabra_id:
        raise ValueError(
            'La partida no tiene una palabra asignada.'
        )

    return Palabra.objects.get(id=palabra_id)


def _crear_respuesta(partida, revelar=False):

    estado = partida.estado_juego
    configuracion = _configuracion(partida)
    palabra = _obtener_palabra(partida)

    mascara = crear_mascara(
        palabra.texto,
        estado.get('letras_propuestas', [])
    )

    ahora = timezone.now()

    respuesta = {
        'partida_id': str(partida.id),
        'estado': partida.estado,
        'mascara': mascara,
        'errores': partida.errores,
        'errores_maximos': configuracion['errores_maximos'],
        'movimientos': partida.movimientos,
        'segundos_restantes': _segundos_restantes(
            partida, ahora
        ),
        'pistas_disponibles': max(
            0,
            configuracion['pistas']
            - estado.get('pistas_usadas', 0)
        ),
        'letras_propuestas': estado.get(
            'letras_propuestas', []
        ),
        'categoria': (
            palabra.categoria.nombre
            if configuracion['mostrar_categoria']
            else None
        ),
    }

    # La puntuación solamente se entrega al finalizar.
    if partida.estado != Partida.Estado.EN_CURSO:
        respuesta['puntaje'] = partida.puntaje

    # La palabra secreta solamente se revela al finalizar.
    if revelar or partida.estado != Partida.Estado.EN_CURSO:
        respuesta['palabra'] = palabra.texto

    return respuesta


def _cerrar_partida(partida, resultado, ahora=None):

    if partida.estado != Partida.Estado.EN_CURSO:
        return

    ahora = ahora or timezone.now()

    configuracion = _configuracion(partida)

    transcurrido = max(
        0,
        int(
            (ahora - partida.inicio_servidor).total_seconds()
        )
    )

    partida.estado = resultado
    partida.fin_servidor = ahora
    partida.duracion_segundos = transcurrido

    if resultado == Partida.Estado.GANADA:

        segundos = max(
            0,
            partida.limite_segundos - transcurrido
        )

        partida.puntaje = calcular_puntuacion(
            segundos_restantes=segundos,
            errores=partida.errores,
            errores_maximos=configuracion['errores_maximos'],
            costo_pistas=partida.estado_juego.get(
                'costo_pistas', 0
            ),
            multiplicador=configuracion['multiplicador'],
            ganada=True
        )

    else:
        partida.puntaje = 0

    partida.save(
        update_fields=[
            'estado',
            'fin_servidor',
            'duracion_segundos',
            'puntaje',
        ]
    )


@transaction.atomic
def crear_partida(usuario, dificultad):

    if dificultad not in CONFIGURACION_NIVELES:
        raise ValueError('Dificultad no válida.')

    anteriores = list(
        Partida.objects.select_for_update().filter(
            usuario=usuario,
            estado=Partida.Estado.EN_CURSO
        )
    )

    ahora = timezone.now()

    # Cerrar cualquier partida anterior.
    for anterior in anteriores:
        _cerrar_partida(
            anterior,
            Partida.Estado.ABANDONADA,
            ahora
        )

    palabra = seleccionar_palabra(
        usuario,
        dificultad
    )

    configuracion = CONFIGURACION_NIVELES[dificultad]

    partida = Partida.objects.create(
        usuario=usuario,
        dificultad=dificultad,
        estado=Partida.Estado.EN_CURSO,
        limite_segundos=configuracion['tiempo'],
        semilla=secrets.randbits(63),
        estado_juego={
            'palabra_id': palabra.id,
            'letras_propuestas': [],
            'errores': 0,
            'pistas_usadas': 0,
            'costo_pistas': 0,
            'ultima_secuencia': 0,
            'respuestas_secuencia': {},
        }
    )

    return _crear_respuesta(partida)


@transaction.atomic
def obtener_estado(partida_id, usuario):

    partida = Partida.objects.select_for_update().filter(
        id=partida_id,
        usuario=usuario
    ).first()

    if partida is None:
        raise Partida.DoesNotExist

    ahora = timezone.now()

    limite = (
        partida.inicio_servidor.timestamp()
        + partida.limite_segundos
    )

    if (
        partida.estado == Partida.Estado.EN_CURSO
        and ahora.timestamp() > limite
    ):
        _cerrar_partida(
            partida,
            Partida.Estado.TIEMPO_AGOTADO,
            ahora
        )

    return _crear_respuesta(partida)


@transaction.atomic
def procesar_accion(
    partida_id,
    usuario,
    numero,
    tipo,
    datos
):

    partida = Partida.objects.select_for_update().filter(
        id=partida_id,
        usuario=usuario
    ).first()

    if partida is None:
        raise Partida.DoesNotExist

    if (
        not isinstance(numero, int)
        or isinstance(numero, bool)
        or numero < 1
    ):
        raise SecuenciaInvalida(
            'Número de secuencia inválido.'
        )

    estado = partida.estado_juego

    cache = estado.get('respuestas_secuencia', {})

    # Evitar ejecutar dos veces la misma solicitud.
    respuesta_anterior = cache.get(str(numero))

    if respuesta_anterior is not None:
        return respuesta_anterior

    ultima = estado.get('ultima_secuencia', 0)

    if numero != ultima + 1:
        raise SecuenciaInvalida(
            'La secuencia de movimientos no es consecutiva.'
        )

    if partida.estado != Partida.Estado.EN_CURSO:
        raise PartidaTerminada(
            'La partida ya finalizó.'
        )

    ahora = timezone.now()

    limite = (
        partida.inicio_servidor.timestamp()
        + partida.limite_segundos
    )

    # Tolerancia máxima de dos segundos por latencia.
    if ahora.timestamp() > limite + TOLERANCIA_RED:

        _cerrar_partida(
            partida,
            Partida.Estado.TIEMPO_AGOTADO,
            ahora
        )

        # Guardar el cierre sin provocar rollback.
        respuesta = _crear_respuesta(partida)

        respuesta['mensaje'] = 'El tiempo ha terminado.'
        respuesta['acierto'] = False

        return respuesta

    palabra = _obtener_palabra(partida)
    configuracion = _configuracion(partida)

    letras = list(
        estado.get('letras_propuestas', [])
    )

    errores = partida.errores

    acierto = False
    aceptado = True
    mensaje = ''

    datos_movimiento = {}

    if not isinstance(datos, dict):
        raise ValueError(
            'Los datos de la acción no son válidos.'
        )

    # =====================================
    # ACCIÓN: LETRA
    # =====================================

    if tipo == 'letra':

        letra_original = datos.get('letra')

        if not isinstance(letra_original, str):
            raise ValueError(
                'Debes enviar una letra válida.'
            )

        letra = normalizar_texto(
            letra_original.strip()
        )

        if not validar_letra(letra):
            raise ValueError(
                'Solo se permite una letra del alfabeto español.'
            )

        if letra in letras:

            aceptado = False
            mensaje = 'Ya probaste esa letra.'

        else:

            letras.append(letra)

            acierto = (
                letra in normalizar_texto(palabra.texto)
            )

            if not acierto:
                errores += 1

            datos_movimiento = {
                'letra': letra,
                'acierto': acierto,
            }

    # =====================================
    # ACCIÓN: PALABRA COMPLETA
    # =====================================

    elif tipo == 'palabra':

        texto = datos.get('texto')

        if not isinstance(texto, str):
            raise ValueError(
                'Debes enviar una palabra válida.'
            )

        texto = texto.strip()

        if not texto or len(texto) > 100:
            raise ValueError(
                'La palabra enviada no es válida.'
            )

        acierto = (
            normalizar_texto(texto)
            == normalizar_texto(palabra.texto)
        )

        if not acierto:
            errores += 2

        datos_movimiento = {
            'palabra': texto,
            'acierto': acierto,
        }

    # =====================================
    # ACCIÓN: PISTA
    # =====================================

    elif tipo == 'pista':

        pistas_usadas = estado.get(
            'pistas_usadas', 0
        )

        if pistas_usadas >= configuracion['pistas']:
            raise ValueError(
                'No tienes pistas disponibles.'
            )

        palabra_normalizada = normalizar_texto(
            palabra.texto
        )

        ocultas = list({
            letra
            for letra in palabra_normalizada
            if letra in 'ABCDEFGHIJKLMNÑOPQRSTUVWXYZ'
            and letra not in letras
        })

        if not ocultas:
            raise ValueError(
                'No quedan letras para revelar.'
            )

        letra = random.choice(ocultas)

        letras.append(letra)

        estado['pistas_usadas'] = pistas_usadas + 1

        estado['costo_pistas'] = (
            estado.get('costo_pistas', 0)
            + configuracion['costo_pista']
        )

        acierto = True

        datos_movimiento = {
            'letra': letra,
            'acierto': True,
        }

    else:

        raise ValueError(
            'Tipo de acción desconocido.'
        )

    # =====================================
    # ACTUALIZAR PARTIDA
    # =====================================

    estado['letras_propuestas'] = letras
    estado['errores'] = errores

    partida.errores = errores

    if aceptado:

        partida.movimientos += 1

        Movimiento.objects.create(
            partida=partida,
            numero=numero,
            tipo=tipo,
            datos=datos_movimiento,
            aceptado=True
        )

    # =====================================
    # DETERMINAR RESULTADO
    # =====================================

    if tipo == 'palabra' and acierto:

        _cerrar_partida(
            partida,
            Partida.Estado.GANADA,
            ahora
        )

    elif (
        tipo != 'palabra'
        and palabra_completa(palabra.texto, letras)
    ):

        _cerrar_partida(
            partida,
            Partida.Estado.GANADA,
            ahora
        )

    elif errores >= configuracion['errores_maximos']:

        _cerrar_partida(
            partida,
            Partida.Estado.PERDIDA,
            ahora
        )

    elif ahora.timestamp() > limite:

        _cerrar_partida(
            partida,
            Partida.Estado.TIEMPO_AGOTADO,
            ahora
        )

    # =====================================
    # GUARDAR SECUENCIA Y RESPUESTA
    # =====================================

    estado['ultima_secuencia'] = numero

    partida.estado_juego = estado

    respuesta = _crear_respuesta(partida)

    respuesta['mensaje'] = mensaje
    respuesta['acierto'] = acierto

    cache[str(numero)] = respuesta

    if len(cache) > MAX_RESPUESTAS_CACHE:

        claves = sorted(
            cache.keys(),
            key=int
        )

        for clave in claves[:-MAX_RESPUESTAS_CACHE]:
            del cache[clave]

    estado['respuestas_secuencia'] = cache

    partida.estado_juego = estado

    partida.save(
        update_fields=[
            'errores',
            'movimientos',
            'estado_juego',
        ]
    )

    return respuesta


@transaction.atomic
def abandonar_partida(partida_id, usuario):

    partida = Partida.objects.select_for_update().filter(
        id=partida_id,
        usuario=usuario
    ).first()

    if partida is None:
        raise Partida.DoesNotExist

    _cerrar_partida(
        partida,
        Partida.Estado.ABANDONADA
    )

    return _crear_respuesta(
        partida,
        revelar=True
    )
