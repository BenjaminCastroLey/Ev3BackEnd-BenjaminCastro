from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from Tienda.formulario import FormVenta
from Tienda.models import Juego, Pedido


def index(request):
    productos = Juego.objects.all()
    return render(request, 'index.html', {'productos': productos})


def comprar(request, id):
    producto = get_object_or_404(Juego, Juego_id=id)
    form = FormVenta(initial={'Juego_id': producto.Juego_id})

    if request.method == 'POST':
        form = FormVenta(request.POST)
        if form.is_valid():
            cantidad = form.cleaned_data['CantidadPedido']

            try:
                with transaction.atomic():
                    producto = Juego.objects.select_for_update().get(Juego_id=id)

                    if cantidad > producto.Stock:
                        form.add_error(
                            'CantidadPedido',
                            'La cantidad solicitada supera el stock disponible.'
                        )
                    else:
                        producto.Stock -= cantidad
                        producto.EstadoVenta = producto.Stock > 0
                        producto.save(update_fields=['Stock', 'EstadoVenta'])

                        pedido = Pedido.objects.create(
                            Juego_id=producto,
                            Nombre=form.cleaned_data['Nombre'],
                            Correo=form.cleaned_data['Correo'],
                            CantidadPedido=cantidad
                        )
                        return redirect('compra_exitosa', pedido_id=pedido.Pedido_id)
            except Juego.DoesNotExist:
                return redirect('home')

    return render(request, 'comprar.html', {
        'juego': producto,
        'form': form,
    })


def compra_exitosa(request, pedido_id):
    pedido = get_object_or_404(Pedido, Pedido_id=pedido_id)
    return render(request, 'compra_exitosa.html', {
        'pedido': pedido,
        'juego': pedido.Juego_id,
    })
