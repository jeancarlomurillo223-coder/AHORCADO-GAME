
import re

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegistroUsuarioForm(UserCreationForm):

    username = forms.CharField(
        max_length=150,
        required=True,
        label="Nombre de usuario",
        widget=forms.TextInput(attrs={
            "placeholder": "Ej. Juan Carlos Martínez",
            "autocomplete": "username"
        })
    )

    email = forms.EmailField(
        required=True,
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={
            "placeholder": "ejemplo@correo.com",
            "autocomplete": "email"
        })
    )

    alias = forms.CharField(
        max_length=50,
        required=False,
        label="Alias de jugador",
        widget=forms.TextInput(attrs={
            "placeholder": "Tu nombre dentro del juego"
        })
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "alias",
            "password1",
            "password2",
        ]

        labels = {
            "username": "Nombre de usuario",
        }

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        username = " ".join(username.split())

        patron = (
            r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+"
            r"(?:[ '-][A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)*"
        )

        if not re.fullmatch(patron, username):
            raise forms.ValidationError(
                "El nombre solo puede contener letras, tildes y espacios. "
                "No se permiten números, guiones bajos ni símbolos."
            )

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                "Este nombre de usuario ya está registrado. "
                "Por favor, utiliza otro."
            )

        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Este correo electrónico ya está registrado."
            )

        return email

    def clean_alias(self):
        alias = self.cleaned_data.get("alias", "").strip()

        if alias and not re.fullmatch(
            r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9_ ]+",
            alias
        ):
            raise forms.ValidationError(
                "El alias solo puede contener letras, números, "
                "espacios y guiones bajos."
            )

        return alias

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data["username"]
        user.email = self.cleaned_data["email"]

        if commit:
            user.save()

        return user
