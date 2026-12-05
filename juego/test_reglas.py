
from django.test import SimpleTestCase

from juego.services.reglas import (
    normalizar_texto,
    validar_letra,
    crear_mascara,
    palabra_completa,
    calcular_puntuacion,
)


class PruebasReglasAhorcado(SimpleTestCase):

    def test_normalizar_tildes(self):
        self.assertEqual(normalizar_texto('ÁRBOL'), 'ARBOL')
        self.assertEqual(normalizar_texto('PINGÜINO'), 'PINGUINO')

    def test_conservar_enie(self):
        self.assertEqual(normalizar_texto('ÑANDÚ'), 'ÑANDU')
        self.assertNotEqual(
            normalizar_texto('N'),
            normalizar_texto('Ñ')
        )

    def test_validar_letras(self):
        self.assertTrue(validar_letra('á'))
        self.assertTrue(validar_letra('ñ'))
        self.assertFalse(validar_letra('7'))
        self.assertFalse(validar_letra('AB'))

    def test_revelar_vocal_con_tilde(self):
        mascara = crear_mascara('ÁRBOL', ['A'])
        self.assertEqual(mascara, 'Á____')

    def test_diferenciar_n_y_enie(self):
        mascara = crear_mascara('MONTAÑA', ['N'])
        self.assertEqual(mascara, '__N____')

    def test_palabra_completa(self):
        self.assertTrue(
            palabra_completa('SOL', ['S', 'O', 'L'])
        )

        self.assertFalse(
            palabra_completa('SOL', ['S', 'O'])
        )

    def test_puntuacion_nivel_normal(self):
        puntos = calcular_puntuacion(
            segundos_restantes=61,
            errores=1,
            errores_maximos=6,
            costo_pistas=0,
            multiplicador=1.5
        )

        self.assertEqual(puntos, 1566)

    def test_derrota_sin_puntos(self):
        puntos = calcular_puntuacion(
            segundos_restantes=30,
            errores=6,
            errores_maximos=6,
            costo_pistas=0,
            multiplicador=1.5,
            ganada=False
        )

        self.assertEqual(puntos, 0)

    def test_puntuacion_minima_por_victoria(self):
        puntos = calcular_puntuacion(
            segundos_restantes=0,
            errores=7,
            errores_maximos=7,
            costo_pistas=500,
            multiplicador=1.0
        )

        self.assertEqual(puntos, 100)
