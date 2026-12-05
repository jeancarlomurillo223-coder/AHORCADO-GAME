
import random

from juego.models import Palabra, Partida


LIMITE_HISTORIAL = 10


def seleccionar_palabra(usuario, dificultad):

    palabras = list(
        Palabra.objects.filter(
            dificultad=dificultad,
            activa=True
        ).values_list('id', flat=True)
    )

    if not palabras:
        raise ValueError(
            'No existen palabras activas para esta dificultad.'
        )

    partidas = Partida.objects.filter(
        usuario=usuario,
        dificultad=dificultad
    ).exclude(
        estado_juego={}
    ).order_by('-inicio_servidor')[:LIMITE_HISTORIAL]

    utilizadas = set()

    for partida in partidas:
        palabra_id = partida.estado_juego.get('palabra_id')

        if palabra_id is not None:
            utilizadas.add(palabra_id)

    disponibles = [
        palabra_id for palabra_id in palabras
        if palabra_id not in utilizadas
    ]

    if not disponibles:
        disponibles = palabras

    seleccionada = random.choice(disponibles)

    return Palabra.objects.get(id=seleccionada)
