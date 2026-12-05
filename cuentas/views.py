import re

from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import get_default_password_validators
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

from .forms import RegistroUsuarioForm
from .models import PerfilJugador


@require_POST
def validar_registro(request):
    username = " ".join(request.POST.get("username", "").strip().split())
    email = request.POST.get("email", "").strip().lower()
    alias = request.POST.get("alias", "").strip()
    password1 = request.POST.get("password1", "")
    password2 = request.POST.get("password2", "")

    errores = {}
    reglas_password = []

    patron_nombre = (
        r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+"
        r"(?:[ '-][A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)*"
    )

    if not username:
        errores["username"] = "Escribe tu nombre de usuario."
    elif len(username) > 150:
        errores["username"] = "El nombre no puede superar 150 caracteres."
    elif not re.fullmatch(patron_nombre, username):
        errores["username"] = (
            "Utiliza letras, tildes y espacios. No se permiten números, "
            "guiones bajos ni símbolos."
        )
    elif User.objects.filter(username__iexact=username).exists():
        errores["username"] = "Este nombre de usuario ya está registrado."

    if not email:
        errores["email"] = "Escribe tu correo electrónico."
    else:
        try:
            validate_email(email)
        except ValidationError:
            errores["email"] = "Introduce un correo electrónico válido."

        if User.objects.filter(email__iexact=email).exists():
            errores["email"] = "Este correo electrónico ya está registrado."

    if len(alias) > 50:
        errores["alias"] = "El alias no puede superar 50 caracteres."
    elif alias and not re.fullmatch(
        r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9_ ]+",
        alias
    ):
        errores["alias"] = (
            "Utiliza letras, números, espacios o guiones bajos."
        )

    usuario = User(username=username, email=email)

    if not password1:
        errores["password1"] = "Escribe una contraseña."
    else:
        claves = {
            "MinimumLengthValidator": "length",
            "UserAttributeSimilarityValidator": "similarity",
            "CommonPasswordValidator": "common",
            "NumericPasswordValidator": "numeric",
        }

        for validator in get_default_password_validators():
            nombre = validator.__class__.__name__
            clave = claves.get(nombre, nombre)

            try:
                validator.validate(password1, user=usuario)
                reglas_password.append({
                    "key": clave,
                    "valid": True,
                    "message": validator.get_help_text()
                })
            except ValidationError as exc:
                reglas_password.append({
                    "key": clave,
                    "valid": False,
                    "message": " ".join(exc.messages)
                })

        if any(not regla["valid"] for regla in reglas_password):
            errores["password1"] = "La contraseña no cumple todos los requisitos."

    if not password2:
        errores["password2"] = "Confirma tu contraseña."
    elif password1 != password2:
        errores["password2"] = "Las contraseñas no coinciden."

    return JsonResponse({
        "valid": not errores,
        "errors": errores,
        "password_rules": reglas_password
    })


def registro(request):
    if request.user.is_authenticated:
        return redirect("juego:menu")

    if request.method == "POST":
        form = RegistroUsuarioForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                usuario = form.save()
                PerfilJugador.objects.create(
                    user=usuario,
                    alias=form.cleaned_data["alias"]
                )

            login(request, usuario)
            return redirect("juego:menu")

    else:
        form = RegistroUsuarioForm()

    return render(request, "cuentas/registro.html", {"form": form})


def iniciar_sesion(request):
    if request.user.is_authenticated:
        return redirect("juego:menu")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            usuario = form.get_user()
            PerfilJugador.objects.get_or_create(user=usuario)
            login(request, usuario)
            return redirect("juego:menu")
    else:
        form = AuthenticationForm()

    return render(request, "cuentas/login.html", {"form": form})


@login_required
@require_POST
def cerrar_sesion(request):
    logout(request)
    return redirect("juego:inicio")
