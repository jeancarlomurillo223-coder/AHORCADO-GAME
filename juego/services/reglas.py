
import unicodedata


ALFABETO = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZ"


CONFIGURACION_NIVELES = {
    'FACIL': {
        'errores_maximos': 7,
        'tiempo': 120,
        'pistas': 2,
        'costo_pista': 50,
        'multiplicador': 1.0,
        'mostrar_categoria': True,
    },

    'NORMAL': {
        'errores_maximos': 6,
        'tiempo': 100,
        'pistas': 1,
        'costo_pista': 100,
        'multiplicador': 1.5,
        'mostrar_categoria': True,
    },

    'DIFICIL': {
        'errores_maximos': 5,
        'tiempo': 90,
        'pistas': 0,
        'costo_pista': 0,
        'multiplicador': 2.0,
        'mostrar_categoria': False,
    },
}


def normalizar_texto(texto):
    """
    Elimina tildes y diéresis, pero conserva la Ñ.
    """

    if not isinstance(texto, str):
        return ''

    texto = texto.upper()

    marcador = '\uE000'

    # Proteger la Ñ antes de eliminar los diacríticos.
    texto = texto.replace('Ñ', marcador)

    texto = unicodedata.normalize('NFD', texto)

    texto = ''.join(
        caracter
        for caracter in texto
        if unicodedata.category(caracter) != 'Mn'
    )

    return texto.replace(marcador, 'Ñ')


def validar_letra(letra):
    """
    Acepta únicamente una letra del alfabeto español.
    """

    if not isinstance(letra, str):
        return False

    letra = normalizar_texto(letra.strip())

    return len(letra) == 1 and letra in ALFABETO


def crear_mascara(palabra, letras_propuestas):
    """
    Revela las letras propuestas y mantiene ocultas
    las restantes.
    """

    palabra = palabra.upper()

    propuestas = {
        normalizar_texto(letra)
        for letra in letras_propuestas
    }

    mascara = []

    for letra in palabra:

        if letra == ' ':
            mascara.append(' ')

        elif normalizar_texto(letra) in propuestas:
            mascara.append(letra)

        else:
            mascara.append('_')

    return ''.join(mascara)


def palabra_completa(palabra, letras_propuestas):
    """
    Comprueba si todas las letras están descubiertas.
    """

    return '_' not in crear_mascara(
        palabra,
        letras_propuestas
    )


def calcular_puntuacion(
    segundos_restantes,
    errores,
    errores_maximos,
    costo_pistas,
    multiplicador,
    ganada=True
):
    """
    Calcula el puntaje oficial del proyecto.
    Las derrotas, abandonos y tiempos agotados valen cero.
    """

    if not ganada:
        return 0

    errores_no_usados = errores_maximos - errores

    puntuacion = (
        500
        + (4 * segundos_restantes)
        + (60 * errores_no_usados)
        - costo_pistas
    )

    puntuacion = round(puntuacion * multiplicador)

    puntuacion_minima = round(100 * multiplicador)

    return max(puntuacion, puntuacion_minima)
