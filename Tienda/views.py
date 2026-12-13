from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render

from .formulario import FormVenta
from .models import Juego
from .services import crear_pedido, propios


def index(request):
    juegos = Juego.objects.select_related("Categoria_id").all()
    return render(request, "index.html", {"productos": juegos})


def detalle(request, id):
    juego = get_object_or_404(Juego, pk=id, EstadoVenta=True)
    return render(request, "detalle.html", {"juego": juego})


@login_required
def comprar(request, id):
    juego = get_object_or_404(Juego, pk=id)
    form = FormVenta(request.POST if request.method == "POST" else None)

    if request.method == "POST" and form.is_valid():
        try:
            pedido = crear_pedido(
                usuario=request.user,
                juego_id=id,
                **form.cleaned_data,
            )
        except ValidationError as error:
            form.add_error(None, error)
            juego.refresh_from_db()
        else:
            return redirect("compra_exitosa", pedido_id=pedido.pk)

    return render(request, "comprar.html", {"form": form, "juego": juego})


@login_required
def compra_exitosa(request, pedido_id):
    pedido = get_object_or_404(propios(request.user), pk=pedido_id)
    return render(request, "compra_exitosa.html", {
        "pedido": pedido,
        "juego": pedido.Juego_id,
    })


@login_required
def mis_pedidos(request):
    return render(request, "mis_pedidos.html", {"pedidos": propios(request.user)})
