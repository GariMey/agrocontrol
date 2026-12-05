"""
Cliente de la API de precios del CENADA (boletines SIMM / PIMA).

La API es la de settings.CENADA_API_URL. Se usa para llenar HistorialPrecio con los
precios mayoristas diarios, que luego alimentan el índice estacional, los costos y el plan.
"""
import re
from datetime import date, timedelta

import requests
from django.conf import settings
from django.db import transaction

from .models import Cultivo, HistorialPrecio
from .servicios import _normalizar, actualizar_precio_actual

FUENTE = 'CENADA'
TIMEOUT = (10, 90)  # la API está en Render gratis: la primera llamada puede tardar en "despertar"


class ErrorCenada(Exception):
    pass


def _get(ruta, **params):
    url = settings.CENADA_API_URL.rstrip('/') + ruta
    try:
        respuesta = requests.get(url, params={k: v for k, v in params.items() if v is not None}, timeout=TIMEOUT)
    except requests.RequestException as e:
        raise ErrorCenada(f'No se pudo conectar con la API del CENADA: {e.__class__.__name__}') from e
    if respuesta.status_code == 404:
        return None
    if respuesta.status_code != 200:
        raise ErrorCenada(f'La API del CENADA respondió {respuesta.status_code} en {ruta}')
    return respuesta.json()


def productos(q=None):
    datos = _get('/productos', q=q)
    return datos['productos'] if datos else []


def historico(producto, desde=None):
    datos = _get('/precios/historico', producto=producto, fecha_inicio=desde.isoformat() if desde else None)
    return datos['series'] if datos else []


def _unidad_base(texto):
    """'Caja plástica (18 kg)' -> 'caja plastica'."""
    return _normalizar(re.sub(r'\(.*?\)', '', texto or ''))


def precio_en_unidad_del_cultivo(cultivo, serie, punto):
    """Precio en la unidad del cultivo, o None si no se puede convertir."""
    if _unidad_base(cultivo.unidad) in ('kg', 'kilo', 'kilos', 'kilogramo') and punto.get('precio_por_kg'):
        return punto['precio_por_kg']
    if _unidad_base(cultivo.unidad) == _unidad_base(serie['unidad']):
        return punto.get('promedio')
    return None


def sincronizar_cultivo(cultivo):
    """Descarga los precios nuevos de un cultivo. Devuelve (nuevos, aviso)."""
    existentes = set(
        cultivo.historial_precios.filter(fuente=FUENTE).values_list('fecha', flat=True)
    )
    desde = max(existentes) + timedelta(days=1) if existentes else None
    series = historico(cultivo.cenada_producto, desde)
    if not series:
        if desde is None:
            return 0, f'«{cultivo.cenada_producto}» no existe en la API del CENADA.'
        return 0, ''  # al día

    serie = series[0]
    nuevos, sin_conversion = [], 0
    for punto in serie['puntos']:
        if punto.get('requiere_revision'):
            continue
        fecha = date.fromisoformat(punto['fecha_plaza'])
        precio = precio_en_unidad_del_cultivo(cultivo, serie, punto)
        if precio is None:
            sin_conversion += 1
            continue
        if fecha not in existentes and precio > 0:
            nuevos.append(HistorialPrecio(cultivo=cultivo, fecha=fecha, precio=round(precio, 2), fuente=FUENTE))
            existentes.add(fecha)

    aviso = ''
    if sin_conversion and not nuevos:
        aviso = (f'{cultivo.nombre}: el CENADA lo cotiza por «{serie["unidad"]}» y el cultivo está en '
                 f'«{cultivo.unidad}». Cambie la unidad del cultivo en el admin.')
    with transaction.atomic():
        HistorialPrecio.objects.bulk_create(nuevos)
        if nuevos:
            actualizar_precio_actual(cultivo)
    return len(nuevos), aviso


def sincronizar(cultivos=None):
    """Sincroniza todos los cultivos vinculados. Devuelve un resumen."""
    if cultivos is None:
        cultivos = Cultivo.objects.exclude(cenada_producto='')
    resumen = {'nuevos': 0, 'cultivos': 0, 'avisos': []}
    for cultivo in cultivos:
        try:
            nuevos, aviso = sincronizar_cultivo(cultivo)
        except ErrorCenada as e:
            resumen['avisos'].append(f'{cultivo.nombre}: {e}')
            if 'conectar' in str(e):
                break  # la API no responde: no seguir intentando cultivo por cultivo
            continue
        resumen['nuevos'] += nuevos
        resumen['cultivos'] += 1 if nuevos else 0
        if aviso:
            resumen['avisos'].append(aviso)
    return resumen
