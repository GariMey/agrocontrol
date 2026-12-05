from django.db import models
from django.utils import timezone

from .constantes import MES_CORTO, REGIONES


class Cultivo(models.Model):
    TIPOS = [
        ('GRANO', 'Grano'),
        ('FRUTA', 'Fruta'),
        ('VERDURA', 'Verdura / hortaliza'),
        ('TUBERCULO', 'Tubérculo / raíz'),
        ('LEGUMBRE', 'Legumbre'),
    ]

    nombre = models.CharField(max_length=100, unique=True)
    tipo = models.CharField(max_length=20, choices=TIPOS, default='VERDURA')
    region = models.CharField('Zona principal', max_length=100, blank=True)
    precio = models.DecimalField(
        'Precio actual (₡ por unidad)', max_digits=10, decimal_places=2, null=True, blank=True
    )
    unidad = models.CharField('Unidad de venta', max_length=30, default='kg')
    cantidad = models.IntegerField('Inventario (unidades)', default=0)
    descripcion = models.TextField(blank=True, null=True)

    # Guía agronómica
    meses_siembra = models.JSONField(default=list, blank=True)
    meses_cosecha = models.JSONField(default=list, blank=True)
    perenne = models.BooleanField(default=False)
    dias_a_cosecha = models.PositiveIntegerField(
        'Días de siembra a (primera) cosecha', null=True, blank=True,
        help_text='Para cultivos trasplantados se cuenta desde el trasplante. Vacío si es perenne.',
    )
    altitud = models.CharField('Altitud recomendada', max_length=60, blank=True)
    rendimiento_ha = models.DecimalField(
        'Rendimiento de referencia (unidades/ha)', max_digits=12, decimal_places=2,
        null=True, blank=True,
    )
    riego = models.TextField('Recomendaciones de riego', blank=True)
    fertilizacion = models.TextField('Recomendaciones de fertilización', blank=True)
    plagas = models.TextField('Plagas, enfermedades y fumigación', blank=True)

    cenada_producto = models.CharField(
        'Producto en el CENADA', max_length=100, blank=True,
        help_text='Slug del producto en la API del CENADA (p. ej. papa-blanca-primera). '
                  'Vacío si el CENADA no lo cotiza.',
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return self.nombre

    @property
    def valor_total(self):
        """Valor del inventario (precio × cantidad)."""
        return (self.precio or 0) * self.cantidad

    @property
    def meses_siembra_texto(self):
        return _meses_texto(self.meses_siembra)

    @property
    def meses_cosecha_texto(self):
        return _meses_texto(self.meses_cosecha)


def _meses_texto(meses):
    """'Nov, Dic, Ene, Feb': empieza después del hueco más grande para respetar el cruce de año."""
    meses = sorted({m for m in meses if m in MES_CORTO})
    if not meses:
        return '—'
    if len(meses) == 12:
        return 'Todo el año'
    huecos = [((meses[(i + 1) % len(meses)] - m) % 12, i) for i, m in enumerate(meses)]
    inicio = (max(huecos)[1] + 1) % len(meses)
    return ', '.join(MES_CORTO[m] for m in meses[inicio:] + meses[:inicio])


class ZonaProduccion(models.Model):
    IMPORTANCIA = [('PRINCIPAL', 'Principal'), ('SECUNDARIA', 'Secundaria')]

    cultivo = models.ForeignKey(Cultivo, on_delete=models.CASCADE, related_name='zonas')
    region = models.CharField(max_length=30, choices=REGIONES)
    cantones = models.CharField('Cantones / zonas', max_length=200, blank=True)
    importancia = models.CharField(max_length=12, choices=IMPORTANCIA, default='PRINCIPAL')
    notas = models.TextField(blank=True)

    class Meta:
        ordering = ['importancia', 'region']
        unique_together = [('cultivo', 'region')]
        verbose_name = 'zona de producción'
        verbose_name_plural = 'zonas de producción'

    def __str__(self):
        return f'{self.cultivo} – {self.get_region_display()}'


class LaborCultivo(models.Model):
    TIPOS = [
        ('PREPARACION', 'Preparación / almácigo'),
        ('SIEMBRA', 'Siembra / trasplante'),
        ('RIEGO', 'Riego'),
        ('FERTILIZACION', 'Fertilización'),
        ('FUMIGACION', 'Fumigación / control de plagas'),
        ('MALEZAS', 'Control de malezas'),
        ('COSECHA', 'Cosecha'),
        ('OTRA', 'Otra labor'),
    ]

    cultivo = models.ForeignKey(Cultivo, on_delete=models.CASCADE, related_name='labores')
    tipo = models.CharField(max_length=15, choices=TIPOS)
    descripcion = models.TextField()
    # Cultivos de ciclo: días respecto a la siembra (negativos = antes de sembrar)
    dia_inicio = models.IntegerField(null=True, blank=True)
    dia_fin = models.IntegerField(null=True, blank=True)
    frecuencia_dias = models.PositiveIntegerField('Repetir cada (días)', null=True, blank=True)
    # Cultivos perennes: meses del año en que se hace la labor
    meses = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ['dia_inicio', 'id']
        verbose_name = 'labor del cultivo'
        verbose_name_plural = 'labores del cultivo'

    def __str__(self):
        return f'{self.cultivo} – {self.get_tipo_display()}'


class HistorialPrecio(models.Model):
    cultivo = models.ForeignKey(Cultivo, on_delete=models.CASCADE, related_name='historial_precios')
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    fecha = models.DateField(default=timezone.localdate)
    fuente = models.CharField(max_length=60, blank=True, help_text='Ej.: PIMA-CENADA, feria, venta propia')

    class Meta:
        ordering = ['-fecha']
        verbose_name = 'precio registrado'
        verbose_name_plural = 'historial de precios'

    def __str__(self):
        return f'{self.cultivo.nombre} - ₡{self.precio} ({self.fecha})'


class Proveedor(models.Model):
    REGIONES_PROVEEDOR = [('NACIONAL', 'Nacional')] + REGIONES

    nombre = models.CharField(max_length=150)
    es_institucion = models.BooleanField('Institución pública', default=False)
    semillas = models.BooleanField(default=False)
    agroquimicos = models.BooleanField('Agroquímicos', default=False)
    analisis_suelo = models.BooleanField('Análisis de suelo', default=False)
    asistencia_tecnica = models.BooleanField('Asistencia técnica', default=False)
    informacion_mercado = models.BooleanField('Información de mercado', default=False)
    region = models.CharField(max_length=30, choices=REGIONES_PROVEEDOR, default='NACIONAL')
    direccion = models.CharField(max_length=250, blank=True)
    telefono = models.CharField(max_length=40, blank=True)
    sitio_web = models.URLField(blank=True)
    notas = models.TextField(blank=True)

    class Meta:
        ordering = ['-es_institucion', 'nombre']
        verbose_name_plural = 'proveedores'

    def __str__(self):
        return self.nombre

    SERVICIOS = [
        ('semillas', 'Semillas'),
        ('agroquimicos', 'Agroquímicos'),
        ('analisis_suelo', 'Análisis de suelo'),
        ('asistencia_tecnica', 'Asistencia técnica'),
        ('informacion_mercado', 'Información de mercado'),
    ]

    @property
    def servicios(self):
        return [etiqueta for campo, etiqueta in self.SERVICIOS if getattr(self, campo)]
