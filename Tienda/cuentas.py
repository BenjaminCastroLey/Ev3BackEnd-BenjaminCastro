from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render


class Registro(UserCreationForm):
    first_name = forms.CharField(label="Nombre", max_length=50)
    email = forms.EmailField(label="Correo", max_length=254)

    class Meta(UserCreationForm.Meta):
        fields = ("username", "first_name", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Ese correo ya está registrado.")
        return email


def registro(request):
    form = Registro(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            form.add_error(None, "Verifica que el usuario y correo estén disponibles.")
        else:
            return redirect("login")
    return render(request, "cuenta.html", {"form": form, "titulo": "Crear cuenta"})