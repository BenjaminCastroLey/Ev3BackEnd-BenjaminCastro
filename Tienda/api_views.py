from django.core.exceptions import ValidationError as ErrorNegocio
from rest_framework import generics, permissions, serializers
from rest_framework.exceptions import MethodNotAllowed
from rest_framework.response import Response

from .models import categoria, Juego
from .permissions import LecturaOPersonal
from .serializers import CategoriaSerializer, JuegoSerializer, NuevoPedido, PedidoSerializer
from .services import crear_pedido, propios


class Categorias(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = CategoriaSerializer
    queryset = categoria.objects.order_by("Nombre")


class Catalogo:
    serializer_class = JuegoSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        juegos = Juego.objects.select_related("Categoria_id").order_by("pk")
        if getattr(self.request.user, "is_staff", False):
            return juegos
        return juegos.filter(EstadoVenta=True)


class Juegos(Catalogo, generics.ListAPIView):
    http_method_names = ["get", "head", "options"]

    def get_queryset(self):
        juegos = super().get_queryset()
        params = self.request.query_params

        if "categoria" in params:
            clave = serializers.IntegerField(min_value=1, max_value=2147483647)
            juegos = juegos.filter(
                Categoria_id=clave.run_validation(params["categoria"])
            )

        buscar = params.get("buscar", "").strip()
        if buscar:
            juegos = juegos.filter(Nombre__icontains=buscar)

        return juegos


class JuegoDetalle(Catalogo, generics.RetrieveUpdateAPIView):
    permission_classes = [LecturaOPersonal]
    http_method_names = ["get", "head", "options", "patch"]


class SoloPropios:
    serializer_class = PedidoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.request.method == "DELETE":
            raise MethodNotAllowed("DELETE")
        return super().get_permissions()

    def get_queryset(self):
        return propios(self.request.user)


class Pedidos(SoloPropios, generics.ListAPIView):
    http_method_names = ["get", "post", "head", "options"]

    def post(self, request):
        entrada = NuevoPedido(data=request.data)
        entrada.is_valid(raise_exception=True)

        try:
            pedido = crear_pedido(usuario=request.user, **entrada.validated_data)
        except ErrorNegocio as error:
            raise serializers.ValidationError({"detalle": error.messages}) from error

        return Response(PedidoSerializer(pedido).data, status=201)


class PedidoDetalle(SoloPropios, generics.RetrieveAPIView):
    http_method_names = ["get", "head", "options"]
