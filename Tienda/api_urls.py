from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import api_views as api


urlpatterns = [
    path("categorias/", api.Categorias.as_view(), name="api-categorias"),
    path("juegos/", api.Juegos.as_view(), name="api-juegos"),
    path("juegos/<int:pk>/", api.JuegoDetalle.as_view(), name="api-juego-detalle"),
    path("token/", TokenObtainPairView.as_view(), name="api-token"),
    path("token/refresh/", TokenRefreshView.as_view(), name="api-token-refresh"),
    path("pedidos/", api.Pedidos.as_view(), name="api-pedidos"),
    path("pedidos/<int:pk>/", api.PedidoDetalle.as_view(), name="api-pedido-detalle"),
]
