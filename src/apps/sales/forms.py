from django import forms
from .models import Sale, SaleItem, Client, Product

class ProductForm(forms.ModelForm):
    """Formulario para productos"""
    
    class Meta:
        model = Product
        fields = [
            'nombre', 'codigo', 'precio', 'stock', 'min_stock', 'categoria',
            'codigo_barras', 'marca', 'proveedor', 'descripcion', 'imagen',
            'activo', 'vendible', 'visible_publico', 'destacado'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'codigo': forms.TextInput(attrs={'class': 'form-control'}),
            'precio': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control'}),
            'min_stock': forms.NumberInput(attrs={'class': 'form-control'}),
            'categoria': forms.TextInput(attrs={'class': 'form-control'}),
            'codigo_barras': forms.TextInput(attrs={'class': 'form-control'}),
            'marca': forms.TextInput(attrs={'class': 'form-control'}),
            'proveedor': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'imagen': forms.TextInput(attrs={'class': 'form-control'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'vendible': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'visible_publico': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'destacado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class SaleForm(forms.ModelForm):
    """Formulario para crear ventas"""
    
    class Meta:
        model = Sale
        fields = [
            'cliente', 'vendedor_id', 'caja_id',
            'subtotal', 'impuestos', 'descuento', 'total',
            'metodo_pago', 'estado', 'observaciones'
        ]
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-control'}),
            'vendedor_id': forms.NumberInput(attrs={'class': 'form-control'}),
            'caja_id': forms.NumberInput(attrs={'class': 'form-control'}),
            'subtotal': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'impuestos': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'descuento': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'total': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'metodo_pago': forms.Select(attrs={'class': 'form-control'}),
            'estado': forms.Select(attrs={'class': 'form-control'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class SaleItemForm(forms.ModelForm):
    """Formulario para ítems de venta"""
    
    class Meta:
        model = SaleItem
        fields = [
            'product', 'cantidad', 'precio_unitario',
            'descuento', 'impuesto', 'subtotal', 'total'
        ]
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control'}),
            'precio_unitario': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'descuento': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'impuesto': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'subtotal': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'total': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

