
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from juego.models import Categoria, Palabra


PALABRAS = {
    'FACIL': {
        'Animales': ['gato', 'perro', 'pato', 'vaca'],
        'Naturaleza': ['árbol', 'flor', 'nube', 'roca'],
        'Hogar': ['mesa', 'silla', 'cama', 'taza'],
        'Alimentos': ['arroz', 'leche', 'queso', 'huevo'],
        'Tecnología': ['ratón', 'cable', 'móvil', 'disco'],
        'Ciencia': ['átomo', 'célula', 'fuerza', 'calor'],
        'Geografía': ['playa', 'isla', 'valle', 'costa'],
        'Profesiones': ['doctor', 'juez', 'actor', 'chef'],
        'Deportes': ['fútbol', 'tenis', 'boxeo', 'rugby'],
        'Transporte': ['avión', 'barco', 'tren', 'moto'],
    },

    'NORMAL': {
        'Animales': ['canguro', 'tortuga', 'pingüino', 'ardilla'],
        'Naturaleza': ['cascada', 'tormenta', 'relámpago', 'glaciar'],
        'Hogar': ['persiana', 'almohada', 'ventana', 'armario'],
        'Alimentos': ['zanahoria', 'espinaca', 'aguacate', 'berenjena'],
        'Tecnología': ['teclado', 'pantalla', 'servidor', 'programa'],
        'Ciencia': ['molécula', 'gravedad', 'energía', 'bacteria'],
        'Geografía': ['desierto', 'altiplano', 'estuario', 'península'],
        'Profesiones': ['abogado', 'enfermero', 'bombero', 'cocinero'],
        'Deportes': ['atletismo', 'esgrima', 'ciclismo', 'natación'],
        'Transporte': ['submarino', 'carruaje', 'patineta', 'bicicleta'],
    },

    'DIFICIL': {
        'Animales': ['ornitorrinco', 'murciélago', 'hipopótamo', 'rinoceronte'],
        'Naturaleza': ['sedimentación', 'polinización', 'biodiversidad', 'evaporación'],
        'Hogar': ['lavavajillas', 'refrigerador', 'calefacción', 'aspiradora'],
        'Alimentos': ['calabacines', 'mantequilla', 'espaguetis', 'hamburguesa'],
        'Tecnología': ['criptografía', 'ciberseguridad', 'computadora', 'cortafuegos'],
        'Ciencia': ['paleontología', 'astrofísica', 'neurociencia', 'termodinámica'],
        'Geografía': ['archipiélago', 'hemisferio', 'acantilado', 'cordilleras'],
        'Profesiones': ['anestesiólogo', 'paleontólogo', 'meteorólogo', 'electricista'],
        'Deportes': ['halterofilia', 'paracaidismo', 'lanzamiento', 'motociclismo'],
        'Transporte': ['aerodeslizador', 'transbordador', 'ferrocarril', 'motocicleta'],
    },
}


LIMITES = {
    'FACIL': (4, 6),
    'NORMAL': (7, 9),
    'DIFICIL': (10, 14),
}


class Command(BaseCommand):

    help = 'Carga y valida el banco de 120 palabras del Ahorcado'

    def handle(self, *args, **options):

        total = 0

        # Validar antes de modificar la base de datos.
        for dificultad, categorias in PALABRAS.items():

            minimo, maximo = LIMITES[dificultad]

            cantidad = sum(len(lista) for lista in categorias.values())

            if cantidad != 40:
                raise CommandError(
                    f'{dificultad}: se requieren 40 palabras.'
                )

            for nombre, palabras in categorias.items():

                if len(palabras) != 4:
                    raise CommandError(
                        f'{nombre}: deben existir 4 palabras.'
                    )

                for palabra in palabras:

                    if not minimo <= len(palabra) <= maximo:
                        raise CommandError(
                            f'Longitud incorrecta: {palabra} '
                            f'({dificultad})'
                        )

            total += cantidad

        if total != 120:
            raise CommandError('El banco debe contener 120 palabras.')

        # Reemplazar el banco anterior de forma atómica.
        with transaction.atomic():

            Palabra.objects.all().delete()

            for dificultad, categorias in PALABRAS.items():

                for nombre, palabras in categorias.items():

                    categoria, _ = Categoria.objects.get_or_create(
                        nombre=nombre
                    )

                    for texto in palabras:

                        Palabra.objects.create(
                            texto=texto,
                            categoria=categoria,
                            dificultad=dificultad,
                            activa=True
                        )

        self.stdout.write(
            self.style.SUCCESS(
                'Banco cargado: 120 palabras verificadas.'
            )
        )
