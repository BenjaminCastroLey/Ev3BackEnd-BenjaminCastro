from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F

from .models import Juego, Pedido


def propios(usuario):
    return Pedido.objects.filter(usuario=usuario).select_related(
        "Juego_id", "usuario"
    ).order_by("-DateTime", "-pk")


@transaction.atomic
def crear_pedido(*, usuario, juego_id, telefono, cantidad):
    if not usuario.is_authenticated or not usuario.is_active:
        raise ValidationError("Se requiere una cuenta activa.")
    if not usuario.email:
        raise ValidationError("La cuenta necesita un correo.")
    if type(cantidad) is not int or not 1 <= cantidad <= 5:
        raise ValidationError("La cantidad debe estar entre 1 y 5.")
    if not isinstance(telefono, str):
        raise ValidationError("Revisa el teléfono.")

    telefono = telefono.strip()
    if not telefono or len(telefono) > 25:
        raise ValidationError("Revisa el teléfono.")

    filas = Juego.objects.filter(
        pk=juego_id,
        EstadoVenta=True,
        Stock__gte=cantidad,
        Valor__gte=0,
    ).update(Stock=F("Stock") - cantidad)

    if filas != 1:
        raise ValidationError("Juego no disponible o stock insuficiente.")

    juego = Juego.objects.get(pk=juego_id)
    juego.EstadoVenta = juego.Stock > 0
    juego.save(update_fields=["EstadoVenta"])

    pedido = Pedido(
        usuario=usuario,
        Juego_id=juego,
        precio_unitario=juego.Valor,
        Nombre=usuario.first_name or usuario.username,
        Correo=usuario.email,
        telefono=telefono,
        CantidadPedido=cantidad,
    )
    pedido.full_clean()
    pedido.save()
    return pedido
