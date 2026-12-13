from django import forms


class FormVenta(forms.Form):
    Juego_id = forms.CharField(widget=forms.HiddenInput())
    Nombre = forms.CharField(
        label="Nombre",
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    Correo = forms.EmailField(
        label="Correo",
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    Telefono = forms.CharField(
        label="Teléfono",
        max_length=25,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    CantidadPedido = forms.IntegerField(
        label="Cantidad",
        min_value=1,
        max_value=5,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 5})
    )