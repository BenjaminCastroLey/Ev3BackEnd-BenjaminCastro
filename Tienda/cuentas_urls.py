from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .cuentas import registro

urlpatterns = [
    path("registro/", registro, name="registro"),
    path("entrar/", LoginView.as_view(template_name="cuenta.html"), name="login"),
    path("salir/", LogoutView.as_view(), name="logout"),
]
