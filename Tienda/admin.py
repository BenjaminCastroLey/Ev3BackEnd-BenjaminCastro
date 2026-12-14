from django.contrib import admin
from django.contrib.humanize.templatetags.humanize import intcomma
from django.utils.html import format_html

from Tienda.models import Juego, Pedido, categoria


@admin.register(categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['Nombre', 'Descripcion']
    search_fields = ['Nombre', 'Descripcion']
    ordering = ['Nombre']


@admin.register(Juego)
class JuegoAdmin(admin.ModelAdmin):
    list_display = ['imagen_previa', 'Nombre', 'Categoria_id', 'precio_clp', 'Stock', 'EstadoVenta']
    list_filter = ['EstadoVenta', 'Categoria_id']
    search_fields = ['Nombre', 'Categoria_id__Nombre']
    ordering = ['Nombre']

    @admin.display(description='Imagen')
    def imagen_previa(self, obj):
        if obj.ImagenCaja:
            return format_html(
                '<img src="{}" width="60" height="60" '
                'style="object-fit:cover; border-radius:6px" />',
                obj.ImagenCaja.url
            )
        return "Sin imagen"

    @admin.display(description='Precio')
    def precio_clp(self, obj):
        return f"$ {intcomma(obj.Valor)}"


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = [
        'CodigoIdentificacion', 'usuario', 'Nombre', 'Correo', 'telefono',
        'Juego_id', 'CantidadPedido', 'total_pedido', 'DateTime'
    ]
    list_filter = ['DateTime']
    search_fields = ['CodigoIdentificacion', 'Nombre', 'Correo', 'telefono', 'usuario__username']
    ordering = ['-DateTime', '-pk']
    readonly_fields = [
        'usuario', 'telefono', 'precio_unitario', 'Pedido_id', 'Juego_id',
        'Nombre', 'Correo', 'CantidadPedido', 'DateTime',
        'CodigoIdentificacion', 'total_pedido'
    ]

    @admin.display(description='Total')
    def total_pedido(self, obj):
        return f"$ {intcomma(obj.total)}"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False