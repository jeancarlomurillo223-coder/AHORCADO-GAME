from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class PerfilJugador(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='perfil'
    )

    alias = models.CharField(
        max_length=50,
        blank=True
    )

    volumen_musica = models.PositiveSmallIntegerField(
        default=70,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    volumen_efectos = models.PositiveSmallIntegerField(
        default=80,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    silenciado = models.BooleanField(default=False)

    def __str__(self):
        return self.alias or self.user.username