"""
Carga la guía agronómica y el directorio de instituciones.

Es seguro ejecutarlo varias veces: crea lo que falta y solo completa campos vacíos,
sin sobrescribir lo que se haya editado en el admin.
"""
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from cultivos.datos_guia import CULTIVOS, PROVEEDORES
from cultivos.models import Cultivo, LaborCultivo, Proveedor, ZonaProduccion

CAMPOS_GUIA = [
    'meses_siembra', 'meses_cosecha', 'perenne', 'dias_a_cosecha', 'altitud',
    'rendimiento_ha', 'riego', 'fertilizacion', 'plagas', 'descripcion',
]


class Command(BaseCommand):
    help = 'Carga (sin sobrescribir) la guía de cultivos de Costa Rica y el directorio de instituciones.'

    @transaction.atomic
    def handle(self, *args, **options):
        creados = completados = 0
        for datos in CULTIVOS:
            datos = dict(datos)
            zonas = datos.pop('zonas', [])
            labores = datos.pop('labores', [])
            for campo in ('precio', 'rendimiento_ha'):
                if datos.get(campo) is not None:
                    datos[campo] = Decimal(str(datos[campo]))

            cultivo = Cultivo.objects.filter(nombre__iexact=datos['nombre']).first()
            if cultivo is None:
                cultivo = Cultivo.objects.create(**datos)
                creados += 1
            else:
                cambios = [c for c in CAMPOS_GUIA if c in datos and not getattr(cultivo, c) and datos[c]]
                for campo in cambios:
                    setattr(cultivo, campo, datos[campo])
                # Vincular con el CENADA. La unidad solo se ajusta si aún no hay precios
                # registrados, para no mezclar precios de unidades distintas.
                if not cultivo.cenada_producto and datos.get('cenada_producto'):
                    cultivo.cenada_producto = datos['cenada_producto']
                    cambios.append('cenada_producto')
                    unidad = datos.get('unidad', 'kg')
                    if cultivo.unidad != unidad and not cultivo.historial_precios.exists():
                        cultivo.unidad = unidad
                        cultivo.rendimiento_ha = datos.get('rendimiento_ha')
                        cambios = list({*cambios, 'unidad', 'rendimiento_ha'})
                if cambios:
                    cultivo.save(update_fields=cambios)
                    completados += 1

            if not cultivo.zonas.exists():
                ZonaProduccion.objects.bulk_create(
                    ZonaProduccion(cultivo=cultivo, region=r, cantones=c, importancia=i) for r, c, i in zonas
                )
            if not cultivo.labores.exists():
                LaborCultivo.objects.bulk_create(_labor(cultivo, l) for l in labores)

        nuevos_prov = 0
        for datos in PROVEEDORES:
            _, nuevo = Proveedor.objects.get_or_create(nombre=datos['nombre'], defaults=datos)
            nuevos_prov += nuevo

        self.stdout.write(self.style.SUCCESS(
            f'Guía cargada: {creados} cultivos nuevos, {completados} completados, '
            f'{nuevos_prov} proveedores nuevos.'
        ))


def _labor(cultivo, labor):
    if isinstance(labor[1], list):  # perenne: (tipo, meses, descripción)
        tipo, meses, descripcion = labor
        return LaborCultivo(cultivo=cultivo, tipo=tipo, meses=meses, descripcion=descripcion)
    tipo, inicio, fin, frecuencia, descripcion = labor
    return LaborCultivo(
        cultivo=cultivo, tipo=tipo, dia_inicio=inicio, dia_fin=fin,
        frecuencia_dias=frecuencia, descripcion=descripcion,
    )
