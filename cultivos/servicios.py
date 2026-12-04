"""Cálculos de la app: índice estacional, plan de cultivo, costos e importación de precios."""
import csv
import io
import unicodedata
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation

from .constantes import MESES, NOMBRE_MES, epoca
from .models import Cultivo, HistorialPrecio

CENTAVO = Decimal('0.01')


# ---------------------------------------------------------------- índice estacional

def indice_estacional(cultivo):
    """
    Índice estacional de precios (método de promedios mensuales).

    1. Promedia los precios de cada mes de cada año.
    2. Promedia cada mes del calendario a través de los años.
    3. Índice = promedio del mes / promedio general × 100.

    Un índice de 120 en marzo significa que en marzo el precio suele estar un 20 % por
    encima del promedio del año. Devuelve None si no hay precios registrados.
    """
    por_anio_mes = defaultdict(list)
    for fecha, precio in cultivo.historial_precios.values_list('fecha', 'precio'):
        por_anio_mes[(fecha.year, fecha.month)].append(precio)
    if not por_anio_mes:
        return None

    por_mes = defaultdict(list)
    for (_, mes), precios in por_anio_mes.items():
        por_mes[mes].append(sum(precios) / len(precios))

    promedios = {mes: sum(v) / len(v) for mes, v in por_mes.items()}
    general = sum(promedios.values()) / len(promedios)

    meses = []
    for mes, nombre in MESES:
        prom = promedios.get(mes)
        meses.append({
            'mes': mes,
            'nombre': nombre,
            'promedio': prom.quantize(CENTAVO) if prom is not None else None,
            'indice': round(float(prom / general * 100), 1) if prom is not None else None,
            'anios': len(por_mes.get(mes, [])),
        })
    con_datos = [m for m in meses if m['indice'] is not None]
    return {
        'meses': meses,
        'general': general.quantize(CENTAVO),
        'meses_con_datos': len(con_datos),
        'meses_faltantes': 12 - len(con_datos),
        'anios': len({anio for anio, _ in por_anio_mes}),
        'registros': sum(len(v) for v in por_anio_mes.values()),
        'mejor': max(con_datos, key=lambda m: m['indice']),
        'peor': min(con_datos, key=lambda m: m['indice']),
    }


# ---------------------------------------------------------------- plan de cultivo

def plan_cultivo(cultivo, fecha_siembra, area_ha=None):
    """Cronograma con fechas reales a partir de la fecha de siembra (cultivos de ciclo)."""
    tareas = []
    for labor in cultivo.labores.filter(dia_inicio__isnull=False):
        inicio = fecha_siembra + timedelta(days=labor.dia_inicio)
        fin = fecha_siembra + timedelta(days=labor.dia_fin) if labor.dia_fin is not None else None
        veces = None
        if fin and labor.frecuencia_dias:
            veces = (fin - inicio).days // labor.frecuencia_dias + 1
        nota = ''
        if labor.tipo == 'RIEGO':
            nota = _nota_riego(inicio, fin or inicio)
        tareas.append({
            'labor': labor, 'inicio': inicio, 'fin': fin, 'veces': veces, 'nota': nota,
        })
    tareas.sort(key=lambda t: (t['inicio'], t['labor'].id))

    cosecha = None
    if cultivo.dias_a_cosecha:
        cosecha = fecha_siembra + timedelta(days=cultivo.dias_a_cosecha)

    produccion = None
    if area_ha and cultivo.rendimiento_ha:
        produccion = (Decimal(area_ha) * cultivo.rendimiento_ha).quantize(Decimal('1'))

    return {
        'tareas': tareas,
        'cosecha': cosecha,
        'fuera_de_epoca': bool(cultivo.meses_siembra) and fecha_siembra.month not in cultivo.meses_siembra,
        'cosecha_en_epoca': cosecha is None or not cultivo.meses_cosecha or cosecha.month in cultivo.meses_cosecha,
        'produccion': produccion,
        'hoy': date.today(),
    }


def _nota_riego(inicio, fin):
    dias = (fin - inicio).days + 1
    secos = sum(1 for i in range(dias) if epoca((inicio + timedelta(days=i)).month) == 'seca')
    if secos == dias:
        return 'Todo el periodo cae en época seca: el riego es indispensable.'
    if secos:
        return f'{secos} de {dias} días caen en época seca: riegue con la frecuencia indicada en esos días.'
    return 'Época lluviosa: riegue solo si pasan varios días sin llover.'


def calendario_perenne(cultivo):
    """Filas (labor, [12 booleanos]) para cultivos perennes."""
    return [
        {'labor': l, 'meses': [m in l.meses for m, _ in MESES]}
        for l in cultivo.labores.filter(dia_inicio__isnull=True)
    ]


# ---------------------------------------------------------------- costos de producción

RUBROS_COSTO = [
    ('semilla', 'Semilla / almácigo'),
    ('fertilizantes', 'Fertilizantes'),
    ('agroquimicos', 'Agroquímicos (fumigación)'),
    ('mano_obra', 'Mano de obra'),
    ('riego', 'Riego (agua, energía, equipo)'),
    ('maquinaria', 'Maquinaria y preparación de suelo'),
    ('alquiler', 'Alquiler de tierra'),
    ('analisis', 'Análisis de suelo y asistencia técnica'),
    ('transporte', 'Transporte y empaque'),
    ('otros', 'Otros'),
]


def calcular_costos(cultivo, datos, indice=None):
    """
    Precio mínimo (punto de equilibrio) y precio sugerido de venta.
    `datos` es el cleaned_data del formulario de costos.
    """
    rendimiento = datos.get('rendimiento_ha') or cultivo.rendimiento_ha
    if not rendimiento:
        return {'error': 'Indique el rendimiento esperado por hectárea.'}
    area = datos['area_ha']
    merma = datos.get('merma_pct') or Decimal(0)
    margen = datos.get('margen_pct') or Decimal(0)

    rubros = [(etiqueta, datos.get(campo) or Decimal(0)) for campo, etiqueta in RUBROS_COSTO]
    costo_total = sum(valor for _, valor in rubros)
    produccion = area * rendimiento * (1 - merma / 100)
    if produccion <= 0 or costo_total <= 0:
        return {'error': 'Ingrese los costos y una producción mayor que cero.'}

    costo_unitario = costo_total / produccion
    precio_sugerido = costo_unitario * (1 + margen / 100)

    resultado = {
        'rubros': [(e, v, v / costo_total * 100) for e, v in rubros if v],
        'costo_total': costo_total.quantize(CENTAVO),
        'produccion': produccion.quantize(Decimal('1')),
        'rendimiento': rendimiento,
        'costo_unitario': costo_unitario.quantize(CENTAVO),
        'precio_sugerido': precio_sugerido.quantize(CENTAVO),
        'precio_actual': cultivo.precio,
    }
    if cultivo.precio:
        resultado['ganancia_actual'] = ((cultivo.precio - costo_unitario) * produccion).quantize(CENTAVO)
        resultado['margen_actual'] = round(float((cultivo.precio - costo_unitario) / costo_unitario * 100), 1)

    if indice:
        meses = []
        for m in indice['meses']:
            if m['promedio'] is None:
                meses.append({'nombre': m['nombre'], 'precio': None})
                continue
            precio = m['promedio']
            meses.append({
                'nombre': m['nombre'],
                'precio': precio,
                'indice': m['indice'],
                'ganancia': ((precio - costo_unitario) * produccion).quantize(CENTAVO),
                'cubre_costos': precio >= costo_unitario,
                'cubre_margen': precio >= precio_sugerido,
            })
        resultado['meses'] = meses
    return resultado


# ---------------------------------------------------------------- importación de precios

def _normalizar(texto):
    texto = unicodedata.normalize('NFKD', str(texto or '')).encode('ascii', 'ignore').decode()
    return texto.strip().lower()


def _fecha(valor):
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    texto = str(valor or '').strip()
    for formato in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%d/%m/%y'):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            pass
    raise ValueError(f'fecha no reconocida "{texto}" (use AAAA-MM-DD o DD/MM/AAAA)')


def _precio(valor):
    if isinstance(valor, (int, float, Decimal)):
        return Decimal(str(valor))
    texto = str(valor or '').replace('₡', '').replace(' ', '').strip()
    if ',' in texto and '.' in texto:
        if texto.rfind(',') > texto.rfind('.'):  # 1.234,56
            texto = texto.replace('.', '').replace(',', '.')
        else:  # 1,234.56
            texto = texto.replace(',', '')
    elif ',' in texto:
        texto = texto.replace(',', '.')
    try:
        precio = Decimal(texto)
    except InvalidOperation:
        raise ValueError(f'precio no válido "{valor}"')
    if precio <= 0:
        raise ValueError(f'precio debe ser mayor que cero ("{valor}")')
    return precio


def _filas_archivo(archivo):
    nombre = archivo.name.lower()
    if nombre.endswith('.xlsx'):
        import openpyxl
        hoja = openpyxl.load_workbook(archivo, read_only=True, data_only=True).active
        return [list(fila) for fila in hoja.iter_rows(values_only=True)]
    contenido = archivo.read()
    try:
        texto = contenido.decode('utf-8-sig')
    except UnicodeDecodeError:
        texto = contenido.decode('latin-1')
    delimitador = ';' if texto.split('\n', 1)[0].count(';') > texto.split('\n', 1)[0].count(',') else ','
    return list(csv.reader(io.StringIO(texto), delimiter=delimitador))


def importar_precios(archivo, fuente_defecto=''):
    """
    Importa precios desde CSV o Excel con columnas: fecha, cultivo, precio[, fuente].
    Devuelve (cantidad_importada, lista_de_errores). No importa nada si hay errores.
    """
    filas = [f for f in _filas_archivo(archivo) if any(c not in (None, '') for c in f)]
    if not filas:
        return 0, ['El archivo está vacío.']

    encabezado = [_normalizar(c) for c in filas[0]]
    faltan = [c for c in ('fecha', 'cultivo', 'precio') if c not in encabezado]
    if faltan:
        return 0, [f'Faltan columnas: {", ".join(faltan)}. La primera fila debe tener: fecha, cultivo, precio, fuente.']
    col = {c: encabezado.index(c) for c in ('fecha', 'cultivo', 'precio', 'fuente') if c in encabezado}

    cultivos = {_normalizar(c.nombre): c for c in Cultivo.objects.all()}
    nuevos, errores = [], []
    for numero, fila in enumerate(filas[1:], start=2):
        fila = list(fila) + [None] * (len(encabezado) - len(fila))
        try:
            cultivo = cultivos.get(_normalizar(fila[col['cultivo']]))
            if cultivo is None:
                raise ValueError(f'cultivo "{fila[col["cultivo"]]}" no existe en la app')
            fuente = str(fila[col['fuente']] or '').strip() if 'fuente' in col else ''
            nuevos.append(HistorialPrecio(
                cultivo=cultivo,
                fecha=_fecha(fila[col['fecha']]),
                precio=_precio(fila[col['precio']]),
                fuente=(fuente or fuente_defecto)[:60],
            ))
        except ValueError as e:
            errores.append(f'Fila {numero}: {e}')
        if len(errores) >= 20:
            errores.append('Se detuvo la revisión después de 20 errores.')
            break

    if errores:
        return 0, errores
    HistorialPrecio.objects.bulk_create(nuevos)
    for cultivo in {p.cultivo for p in nuevos}:
        actualizar_precio_actual(cultivo)
    return len(nuevos), []


def actualizar_precio_actual(cultivo):
    """El precio actual del cultivo pasa a ser el registro más reciente del historial."""
    ultimo = cultivo.historial_precios.order_by('-fecha', '-id').first()
    if ultimo and ultimo.precio != cultivo.precio:
        cultivo.precio = ultimo.precio
        cultivo.save(update_fields=['precio'])


def nombre_mes(mes):
    return NOMBRE_MES.get(mes, '')
