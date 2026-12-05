
import uuid

from django.db import models
from django.db.models import Q
from django.contrib.auth.models import User
from django.utils import timezone


class Categoria(models.Model):

    nombre = models.CharField(
        max_length=100,
        unique=True
    )

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']


class Palabra(models.Model):

    class Dificultad(models.TextChoices):
        FACIL = 'FACIL', 'Fácil'
        NORMAL = 'NORMAL', 'Normal'
        DIFICIL = 'DIFICIL', 'Difícil'

    texto = models.CharField(max_length=100)

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='palabras'
    )

    dificultad = models.CharField(
        max_length=10,
        choices=Dificultad.choices
    )

    activa = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.texto} ({self.get_dificultad_display()})'

    class Meta:
        verbose_name = 'Palabra'
        verbose_name_plural = 'Palabras'
        ordering = ['dificultad', 'texto']
        constraints = [
            models.UniqueConstraint(
                fields=['texto', 'dificultad'],
                name='uq_palabra_texto_dificultad'
            )
        ]


class Partida(models.Model):

    class Dificultad(models.TextChoices):
        FACIL = 'FACIL', 'Fácil'
        NORMAL = 'NORMAL', 'Normal'
        DIFICIL = 'DIFICIL', 'Difícil'

    class Estado(models.TextChoices):
        EN_CURSO = 'EN_CURSO', 'En curso'
        GANADA = 'GANADA', 'Ganada'
        PERDIDA = 'PERDIDA', 'Perdida'
        TIEMPO_AGOTADO = 'TIEMPO_AGOTADO', 'Tiempo agotado'
        ABANDONADA = 'ABANDONADA', 'Abandonada'

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='partidas'
    )

    dificultad = models.CharField(
        max_length=10,
        choices=Dificultad.choices
    )

    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.EN_CURSO
    )

    inicio_servidor = models.DateTimeField(
        default=timezone.now
    )

    limite_segundos = models.PositiveIntegerField()

    fin_servidor = models.DateTimeField(
        null=True,
        blank=True
    )

    duracion_segundos = models.PositiveIntegerField(
        default=0
    )

    puntaje = models.PositiveIntegerField(default=0)

    errores = models.PositiveSmallIntegerField(default=0)

    movimientos = models.PositiveIntegerField(default=0)

    estado_juego = models.JSONField(default=dict)

    semilla = models.PositiveBigIntegerField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f'{self.usuario.username} - {self.get_dificultad_display()}'

    class Meta:
        verbose_name = 'Partida'
        verbose_name_plural = 'Partidas'

        constraints = [
            models.UniqueConstraint(
                fields=['usuario'],
                condition=Q(estado='EN_CURSO'),
                name='uq_partida_en_curso_usuario'
            )
        ]

        indexes = [
            models.Index(
                fields=['dificultad', 'estado', 'puntaje'],
                name='idx_partida_ranking'
            )
        ]


class Movimiento(models.Model):

    class Tipo(models.TextChoices):
        LETRA = 'letra', 'Letra'
        PALABRA = 'palabra', 'Palabra'
        PISTA = 'pista', 'Pista'

    partida = models.ForeignKey(
        Partida,
        on_delete=models.CASCADE,
        related_name='registros_movimientos'
    )

    numero = models.PositiveIntegerField()

    tipo = models.CharField(
        max_length=10,
        choices=Tipo.choices
    )

    datos = models.JSONField(default=dict)

    creado_en = models.DateTimeField(
        auto_now_add=True
    )

    aceptado = models.BooleanField(default=True)

    def __str__(self):
        return f'Movimiento {self.numero} - {self.partida_id}'

    class Meta:
        verbose_name = 'Movimiento'
        verbose_name_plural = 'Movimientos'
        ordering = ['numero']

        constraints = [
            models.UniqueConstraint(
                fields=['partida', 'numero'],
                name='uq_movimiento_partida_numero'
            )
        ]
