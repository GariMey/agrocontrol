from decimal import Decimal

from django import forms
from django.utils import timezone

from .constantes import MESES, REGIONES
from .models import Cultivo, HistorialPrecio, Proveedor
from .servicios import RUBROS_COSTO


class FormBootstrap:
    """Agrega las clases de Bootstrap a los widgets."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            clase = 'form-select' if isinstance(campo.widget, forms.Select) else 'form-control'
            if isinstance(campo.widget, forms.CheckboxSelectMultiple):
                continue
            campo.widget.attrs.setdefault('class', clase)


class FiltroCultivosForm(FormBootstrap, forms.Form):
    q = forms.CharField(label='Nombre', required=False)
    tipo = forms.ChoiceField(choices=[('', 'Todos')] + Cultivo.TIPOS, required=False)
    region = forms.ChoiceField(label='Región', choices=[('', 'Todas')] + REGIONES, required=False)
    mes_siembra = forms.TypedChoiceField(
        label='Se siembra en', choices=[('', 'Cualquier mes')] + MESES, coerce=int, required=False, empty_value=None,
    )


class PlanForm(FormBootstrap, forms.Form):
    cultivo = forms.ModelChoiceField(queryset=Cultivo.objects.all(), empty_label='Seleccione...')
    fecha_siembra = forms.DateField(
        label='Fecha de siembra o trasplante', widget=forms.DateInput(attrs={'type': 'date'}),
        initial=timezone.localdate,
    )
    area_ha = forms.DecimalField(label='Área (hectáreas)', min_value=Decimal('0.01'), required=False,
                                 max_digits=8, decimal_places=2)


class RegistrarPrecioForm(FormBootstrap, forms.ModelForm):
    class Meta:
        model = HistorialPrecio
        fields = ['cultivo', 'fecha', 'precio', 'fuente']
        widgets = {'fecha': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}
        labels = {'precio': 'Precio (₡ por unidad)'}

    def clean_precio(self):
        precio = self.cleaned_data['precio']
        if precio <= 0:
            raise forms.ValidationError('El precio debe ser mayor que cero.')
        return precio


class ImportarPreciosForm(FormBootstrap, forms.Form):
    archivo = forms.FileField(help_text='CSV o Excel (.xlsx) con columnas: fecha, cultivo, precio, fuente')
    fuente = forms.CharField(label='Fuente (si el archivo no la trae)', required=False, initial='PIMA-CENADA',
                             max_length=60)

    def clean_archivo(self):
        archivo = self.cleaned_data['archivo']
        if not archivo.name.lower().endswith(('.csv', '.xlsx')):
            raise forms.ValidationError('El archivo debe ser .csv o .xlsx')
        if archivo.size > 5 * 1024 * 1024:
            raise forms.ValidationError('El archivo no puede pasar de 5 MB.')
        return archivo


def _colones(etiqueta):
    return forms.DecimalField(label=etiqueta, required=False, min_value=0, max_digits=14, decimal_places=2,
                              widget=forms.NumberInput(attrs={'step': 'any', 'placeholder': '0'}))


class CostosForm(FormBootstrap, forms.Form):
    cultivo = forms.ModelChoiceField(queryset=Cultivo.objects.all(), empty_label='Seleccione...')
    area_ha = forms.DecimalField(label='Área (hectáreas)', min_value=Decimal('0.01'), initial=1,
                                 max_digits=8, decimal_places=2)
    rendimiento_ha = forms.DecimalField(
        label='Rendimiento esperado por hectárea', required=False, min_value=Decimal('0.01'),
        max_digits=12, decimal_places=2, help_text='Si lo deja vacío se usa el de referencia del cultivo.',
    )
    merma_pct = forms.DecimalField(label='Pérdidas / producto no vendible (%)', initial=10, min_value=0,
                                   max_value=90, max_digits=5, decimal_places=2)
    margen_pct = forms.DecimalField(label='Ganancia deseada (%)', initial=25, min_value=0, max_value=500,
                                    max_digits=6, decimal_places=2)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo, etiqueta in RUBROS_COSTO:
            self.fields[campo] = _colones(f'{etiqueta} (₡)')
            self.fields[campo].widget.attrs['class'] = 'form-control'

    def rubros(self):
        return [self[campo] for campo, _ in RUBROS_COSTO]


class FiltroProveedoresForm(FormBootstrap, forms.Form):
    servicio = forms.ChoiceField(choices=[('', 'Todos los servicios')] + Proveedor.SERVICIOS, required=False)
    region = forms.ChoiceField(label='Región', choices=[('', 'Todas')] + Proveedor.REGIONES_PROVEEDOR,
                               required=False)
