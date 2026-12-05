from django import forms
from django.contrib import admin

from .constantes import MESES
from .models import Cultivo, HistorialPrecio, LaborCultivo, Proveedor, ZonaProduccion


def _campo_meses(etiqueta):
    return forms.TypedMultipleChoiceField(
        label=etiqueta, choices=MESES, coerce=int, required=False, widget=forms.CheckboxSelectMultiple,
    )


class CultivoAdminForm(forms.ModelForm):
    meses_siembra = _campo_meses('Meses de siembra')
    meses_cosecha = _campo_meses('Meses de cosecha')

    class Meta:
        model = Cultivo
        fields = '__all__'


class LaborAdminForm(forms.ModelForm):
    meses = _campo_meses('Meses (solo cultivos perennes)')

    class Meta:
        model = LaborCultivo
        fields = '__all__'


class ZonaInline(admin.TabularInline):
    model = ZonaProduccion
    extra = 0


class LaborInline(admin.StackedInline):
    model = LaborCultivo
    form = LaborAdminForm
    extra = 0
    fields = ['tipo', 'descripcion', ('dia_inicio', 'dia_fin', 'frecuencia_dias'), 'meses']


@admin.register(Cultivo)
class CultivoAdmin(admin.ModelAdmin):
    form = CultivoAdminForm
    list_display = ['nombre', 'tipo', 'region', 'precio', 'unidad', 'cantidad', 'meses_siembra_texto']
    list_filter = ['tipo', 'perenne', 'zonas__region']
    search_fields = ['nombre', 'region']
    inlines = [ZonaInline, LaborInline]
    fieldsets = [
        (None, {'fields': ['nombre', 'tipo', 'region', 'descripcion']}),
        ('Precio e inventario', {'fields': ['precio', 'unidad', 'cantidad']}),
        ('Guía agronómica', {'fields': [
            'meses_siembra', 'meses_cosecha', 'perenne', 'dias_a_cosecha', 'altitud', 'rendimiento_ha',
            'riego', 'fertilizacion', 'plagas',
        ]}),
        ('Precios del CENADA', {'fields': ['cenada_producto']}),
    ]

    @admin.display(description='Siembra')
    def meses_siembra_texto(self, obj):
        return obj.meses_siembra_texto


@admin.register(HistorialPrecio)
class HistorialPrecioAdmin(admin.ModelAdmin):
    list_display = ['cultivo', 'fecha', 'precio', 'fuente']
    list_filter = ['cultivo', 'fuente']
    date_hierarchy = 'fecha'


@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'region', 'telefono', 'semillas', 'agroquimicos', 'analisis_suelo',
                    'asistencia_tecnica', 'es_institucion']
    list_filter = ['region', 'es_institucion', 'semillas', 'agroquimicos', 'analisis_suelo']
    search_fields = ['nombre', 'direccion', 'notas']
