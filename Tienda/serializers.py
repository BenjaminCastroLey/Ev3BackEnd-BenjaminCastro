from rest_framework import serializers

from .models import categoria, Juego, Pedido


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = categoria
        fields = ("Categoria_id", "Nombre", "Descripcion")


class JuegoSerializer(serializers.ModelSerializer):
    categoria = serializers.CharField(source="Categoria_id.Nombre", read_only=True)
    precio = serializers.IntegerField(source="Valor", min_value=0, max_value=2147483647)
    stock = serializers.IntegerField(source="Stock", min_value=0, max_value=2147483647)
    disponible = serializers.BooleanField(source="EstadoVenta")
    agotado = serializers.SerializerMethodField()
    imagen = serializers.ImageField(source="ImagenCaja", read_only=True)

    class Meta:
        model = Juego
        fields = (
            "Juego_id", "Nombre", "categoria", "precio", "stock",
            "disponible", "agotado", "imagen", "EdadRequerida",
            "CantidadJugadores",
        )
        read_only_fields = ("Nombre", "EdadRequerida", "CantidadJugadores")

    def get_agotado(self, obj):
        return obj.Stock <= 0

    def validate(self, attrs):
        campos_permitidos = {"precio", "stock", "disponible"}
        if not attrs or set(self.initial_data) - campos_permitidos:
            raise serializers.ValidationError(
                "Usa solo precio, stock o disponible."
            )
        return attrs

    def update(self, instance, validated_data):
        for campo, valor in validated_data.items():
            setattr(instance, campo, valor)
        instance.save(update_fields=list(validated_data))
        instance.refresh_from_db()
        return instance


class PedidoSerializer(serializers.ModelSerializer):
    usuario = serializers.CharField(source="usuario.username", read_only=True)
    juego = serializers.StringRelatedField(source="Juego_id")
    total = serializers.IntegerField(read_only=True)

    class Meta:
        model = Pedido
        fields = (
            "Pedido_id", "usuario", "CodigoIdentificacion", "juego",
            "CantidadPedido", "precio_unitario", "total", "DateTime",
            "telefono",
        )


class NuevoPedido(serializers.Serializer):
    juego_id = serializers.IntegerField(min_value=1, max_value=2147483647)
    telefono = serializers.CharField(max_length=25)
    cantidad = serializers.IntegerField(min_value=1, max_value=5)
