
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Sum, Max, Count
from django.shortcuts import render
from django.utils import timezone

from juego.models import Partida


@login_required
def resumen(request):

    partidas = Partida.objects.filter(
        usuario=request.user
    ).exclude(
        estado='EN_CURSO'
    )

    total_partidas = partidas.count()

    ganadas = partidas.filter(estado='GANADA')

    total_ganadas = ganadas.count()

    perdidas = partidas.filter(
        estado='PERDIDA'
    ).count()

    tiempo_agotado = partidas.filter(
        estado='TIEMPO_AGOTADO'
    ).count()

    abandonadas = partidas.filter(
        estado='ABANDONADA'
    ).count()

    datos = partidas.aggregate(
        puntos_totales=Sum('puntaje'),
        mejor_puntaje=Max('puntaje'),
        promedio_duracion=Avg('duracion_segundos'),
    )

    porcentaje_victorias = (
        round((total_ganadas / total_partidas) * 100, 1)
        if total_partidas else 0
    )

    mejores_partidas = ganadas.order_by(
        '-puntaje'
    )[:5]

    partidas_recientes = partidas.order_by(
        '-inicio_servidor'
    )[:10]

    # --------------------------------
    # DATOS PARA EL GRÁFICO DE RESULTADOS
    # --------------------------------

    grafico_resultados = {
        'labels': [
            'Victorias',
            'Derrotas',
            'Tiempo agotado',
            'Abandonadas',
        ],
        'datos': [
            total_ganadas,
            perdidas,
            tiempo_agotado,
            abandonadas,
        ],
    }

    # --------------------------------
    # DATOS PARA EL GRÁFICO POR DIFICULTAD
    # --------------------------------

    dificultades = ['FACIL', 'NORMAL', 'DIFICIL']

    nombres_dificultad = {
        'FACIL': 'Fácil',
        'NORMAL': 'Normal',
        'DIFICIL': 'Difícil',
    }

    promedios = partidas.values(
        'dificultad'
    ).annotate(
        promedio=Avg('puntaje')
    )

    promedios_dict = {
        item['dificultad']: round(item['promedio'] or 0, 1)
        for item in promedios
    }

    grafico_dificultad = {
        'labels': [
            nombres_dificultad[nivel]
            for nivel in dificultades
        ],
        'datos': [
            promedios_dict.get(nivel, 0)
            for nivel in dificultades
        ],
    }

    # --------------------------------
    # DATOS PARA LA EVOLUCIÓN DE PUNTUACIONES
    # --------------------------------

    ultimas_partidas = list(
        partidas.order_by('-inicio_servidor')[:10]
    )

    ultimas_partidas.reverse()

    grafico_evolucion = {
        'labels': [
            timezone.localtime(partida.inicio_servidor).strftime(
                '%d/%m %H:%M'
            )
            for partida in ultimas_partidas
        ],
        'datos': [
            partida.puntaje
            for partida in ultimas_partidas
        ],
    }

    contexto = {
        'total_partidas': total_partidas,
        'total_ganadas': total_ganadas,
        'perdidas': perdidas,
        'tiempo_agotado': tiempo_agotado,
        'abandonadas': abandonadas,
        'puntos_totales': datos['puntos_totales'] or 0,
        'mejor_puntaje': datos['mejor_puntaje'] or 0,
        'promedio_duracion': round(
            datos['promedio_duracion'] or 0
        ),
        'porcentaje_victorias': porcentaje_victorias,
        'mejores_partidas': mejores_partidas,
        'partidas_recientes': partidas_recientes,

        'grafico_resultados': grafico_resultados,
        'grafico_dificultad': grafico_dificultad,
        'grafico_evolucion': grafico_evolucion,
    }

    return render(
        request,
        'estadisticas/resumen.html',
        contexto
    )
