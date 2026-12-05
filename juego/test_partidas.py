
from django.test import TestCase
from django.contrib.auth.models import User

from juego.models import Categoria, Palabra, Partida, Movimiento

from juego.services.partidas import (
    crear_partida,
    procesar_accion,
    abandonar_partida,
    SecuenciaInvalida,
)


class PruebasMotorPartidas(TestCase):

    def setUp(self):
        self.usuario = User.objects.create_user(
            username='jugador_prueba',
            password='Prueba123456'
        )

        self.categoria = Categoria.objects.create(
            nombre='Pruebas'
        )

        self.palabra = Palabra.objects.create(
            texto='GATO',
            categoria=self.categoria,
            dificultad='FACIL',
            activa=True
        )

    def nueva_partida(self):
        respuesta = crear_partida(
            self.usuario,
            'FACIL'
        )

        self.partida_id = respuesta['partida_id']

        return respuesta

    def accion(self, numero, tipo, datos):
        return procesar_accion(
            self.partida_id,
            self.usuario,
            numero,
            tipo,
            datos
        )

    def test_crear_partida(self):
        respuesta = self.nueva_partida()

        self.assertEqual(respuesta['estado'], 'EN_CURSO')
        self.assertEqual(respuesta['mascara'], '____')
        self.assertNotIn('palabra', respuesta)

        self.assertEqual(
            Partida.objects.filter(
                usuario=self.usuario,
                estado='EN_CURSO'
            ).count(),
            1
        )

    def test_letra_correcta(self):
        self.nueva_partida()

        respuesta = self.accion(
            1, 'letra', {'letra': 'G'}
        )

        self.assertEqual(respuesta['mascara'], 'G___')
        self.assertEqual(respuesta['errores'], 0)
        self.assertEqual(respuesta['movimientos'], 1)

    def test_letra_incorrecta(self):
        self.nueva_partida()

        respuesta = self.accion(
            1, 'letra', {'letra': 'Z'}
        )

        self.assertEqual(respuesta['errores'], 1)

    def test_letra_repetida(self):
        self.nueva_partida()

        self.accion(1, 'letra', {'letra': 'G'})

        respuesta = self.accion(
            2, 'letra', {'letra': 'G'}
        )

        self.assertEqual(respuesta['movimientos'], 1)
        self.assertEqual(respuesta['errores'], 0)

        self.assertEqual(
            Movimiento.objects.filter(
                partida_id=self.partida_id
            ).count(),
            1
        )

    def test_palabra_incorrecta(self):
        self.nueva_partida()

        respuesta = self.accion(
            1, 'palabra', {'texto': 'PERRO'}
        )

        self.assertEqual(respuesta['errores'], 2)
        self.assertEqual(respuesta['estado'], 'EN_CURSO')

    def test_ganar_partida(self):
        self.nueva_partida()

        letras = ['G', 'A', 'T', 'O']

        respuesta = None

        for numero, letra in enumerate(letras, start=1):
            respuesta = self.accion(
                numero,
                'letra',
                {'letra': letra}
            )

        self.assertEqual(respuesta['estado'], 'GANADA')
        self.assertEqual(respuesta['palabra'], 'GATO')
        self.assertGreater(respuesta.get('puntaje', 0), 0)

        partida = Partida.objects.get(id=self.partida_id)

        self.assertGreater(partida.puntaje, 0)
        self.assertIsNotNone(partida.fin_servidor)

    def test_perder_por_errores(self):
        self.nueva_partida()

        letras = ['B', 'C', 'D', 'E', 'F', 'H', 'I']

        respuesta = None

        for numero, letra in enumerate(letras, start=1):
            respuesta = self.accion(
                numero,
                'letra',
                {'letra': letra}
            )

        self.assertEqual(respuesta['estado'], 'PERDIDA')
        self.assertEqual(respuesta['errores'], 7)
        self.assertEqual(respuesta.get('palabra'), 'GATO')

        partida = Partida.objects.get(id=self.partida_id)

        self.assertEqual(partida.puntaje, 0)

    def test_utilizar_pista(self):
        self.nueva_partida()

        respuesta = self.accion(
            1,
            'pista',
            {}
        )

        self.assertEqual(respuesta['movimientos'], 1)
        self.assertEqual(respuesta['errores'], 0)
        self.assertNotEqual(respuesta['mascara'], '____')

    def test_abandonar_partida(self):
        self.nueva_partida()

        respuesta = abandonar_partida(
            self.partida_id,
            self.usuario
        )

        self.assertEqual(respuesta['estado'], 'ABANDONADA')
        self.assertEqual(respuesta['palabra'], 'GATO')

        partida = Partida.objects.get(id=self.partida_id)

        self.assertEqual(partida.puntaje, 0)

    def test_secuencia_invalida(self):
        self.nueva_partida()

        with self.assertRaises(SecuenciaInvalida):
            self.accion(
                2,
                'letra',
                {'letra': 'G'}
            )

    def test_una_sola_partida_activa(self):
        self.nueva_partida()

        segunda = crear_partida(
            self.usuario,
            'FACIL'
        )

        self.assertNotEqual(
            segunda['partida_id'],
            self.partida_id
        )

        self.assertEqual(
            Partida.objects.filter(
                usuario=self.usuario,
                estado='EN_CURSO'
            ).count(),
            1
        )

        anterior = Partida.objects.get(
            id=self.partida_id
        )

        self.assertEqual(
            anterior.estado,
            'ABANDONADA'
        )

    def test_otro_usuario_no_puede_acceder(self):
        self.nueva_partida()

        otro_usuario = User.objects.create_user(
            username='otro_jugador',
            password='Prueba123456'
        )

        with self.assertRaises(Partida.DoesNotExist):
            from juego.services.partidas import obtener_estado

            obtener_estado(
                self.partida_id,
                otro_usuario
            )

    def test_palabra_secreta_no_se_expone(self):
        respuesta = self.nueva_partida()

        self.assertNotIn('palabra', respuesta)
        self.assertNotIn('GATO', str(respuesta))

    def test_movimiento_repetido_no_se_ejecuta_dos_veces(self):
        self.nueva_partida()

        primera = self.accion(
            1, 'letra', {'letra': 'G'}
        )

        segunda = self.accion(
            1, 'letra', {'letra': 'G'}
        )

        self.assertEqual(primera, segunda)

        self.assertEqual(
            Movimiento.objects.filter(
                partida_id=self.partida_id
            ).count(),
            1
        )

        partida = Partida.objects.get(
            id=self.partida_id
        )

        self.assertEqual(partida.movimientos, 1)
