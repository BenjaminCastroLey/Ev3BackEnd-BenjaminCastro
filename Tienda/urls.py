from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('juegos/<int:id>/', views.detalle, name='detalle'),
    path('comprar/<int:id>/', views.comprar, name='comprar'),
    path('mis-pedidos/', views.mis_pedidos, name='mis_pedidos'),
    path('compra-exitosa/<int:pedido_id>/', views.compra_exitosa, name='compra_exitosa'),
]
