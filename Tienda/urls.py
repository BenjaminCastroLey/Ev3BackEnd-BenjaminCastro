from django.urls import path
from . import views
from django.contrib.auth.views import LoginView, LogoutView
from .cuentas import registro

urlpatterns = [
    path('', views.index, name='home'),
    path('compra-exitosa/<int:pedido_id>/', views.compra_exitosa, name='compra_exitosa'),
    path("registro/", registro, name="registro"),
    path("entrar/", LoginView.as_view(template_name="cuenta.html"), name="login"),
    path("salir/", LogoutView.as_view(), name="logout"),
]
