# cultivos/views.py
import csv
from collections import Counter

import openpyxl
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Max, Sum
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from . import cenada
from .constantes import MESES, NOMBRE_MES, REGIONES, epoca
from .forms import (
    CostosForm, FiltroCultivosForm, FiltroProveedoresForm, ImportarPreciosForm, PlanForm,
    RegistrarPrecioForm,
)
from .models import Cultivo, HistorialPrecio, Proveedor, ZonaProduccion
from .servicios import (
    actualizar_precio_actual, calcular_costos, calendario_perenne, importar_precios,
    indice_estacional, plan_cultivo,
)


def inicio(request):
    mes = timezone.localdate().month
    cultivos = list(Cultivo.objects.all())
    context = {
        'titulo': 'Inicio - AgroControl',
        'mes': NOMBRE_MES[mes],
        'epoca': epoca(mes),
        'total_cultivos': len(cultivos),
        'sembrar': [c for c in cultivos if mes in c.meses_siembra],
        'cosechar': [c for c in cultivos if mes in c.meses_cosecha],
        'total_precios': HistorialPrecio.objects.count(),
        'total_proveedores': Proveedor.objects.count(),
    }
    return render(request, 'inicio.html', context)


def lista_cultivos(request):
    form = FiltroCultivosForm(request.GET or None)
    cultivos = Cultivo.objects.all()
    mes = None
    if form.is_valid():
        datos = form.cleaned_data
        if datos['q']:
            cultivos = cultivos.filter(nombre__icontains=datos['q'])
        if datos['tipo']:
            cultivos = cultivos.filter(tipo=datos['tipo'])
        if datos['region']:
            cultivos = cultivos.filter(zonas__region=datos['region']).distinct()
        mes = datos['mes_siembra']
    cultivos = list(cultivos)
    if mes:  # JSONField no admite __contains en SQLite
        cultivos = [c for c in cultivos if mes in c.meses_siembra]
    return render(request, 'cultivos/lista.html', {
        'titulo': 'Cultivos - AgroControl', 'cultivos': cultivos, 'form': form,
        'total_cultivos': len(cultivos),
    })


def buscar_cultivos(request):
    """Ruta antigua: la búsqueda ahora está en la lista de cultivos."""
    url = reverse('lista_cultivos')
    return redirect(f'{url}?{request.GET.urlencode()}' if request.GET else url)


def detalle_cultivo(request, pk):
    cultivo = get_object_or_404(Cultivo, pk=pk)
    return render(request, 'cultivos/detalle.html', {
        'cultivo': cultivo,
        'zonas': cultivo.zonas.all(),
        'labores_ciclo': cultivo.labores.filter(dia_inicio__isnull=False),
        'calendario_perenne': calendario_perenne(cultivo),
        'meses': MESES,
        'indice': indice_estacional(cultivo),
        'ultimos_precios': cultivo.historial_precios.all()[:8],
    })


def calendario_siembra(request):
    form = FiltroCultivosForm(request.GET or None)
    cultivos = Cultivo.objects.all()
    if form.is_valid():
        if form.cleaned_data['tipo']:
            cultivos = cultivos.filter(tipo=form.cleaned_data['tipo'])
        if form.cleaned_data['region']:
            cultivos = cultivos.filter(zonas__region=form.cleaned_data['region']).distinct()
    mes_actual = timezone.localdate().month
    filas = [{
        'cultivo': c,
        'celdas': [{'siembra': m in c.meses_siembra, 'cosecha': m in c.meses_cosecha, 'actual': m == mes_actual}
                   for m, _ in MESES],
    } for c in cultivos]
    encabezado = [{'mes': m, 'nombre': n[:3], 'epoca': epoca(m), 'actual': m == mes_actual} for m, n in MESES]
    return render(request, 'cultivos/calendario.html', {
        'filas': filas, 'encabezado': encabezado, 'form': form, 'total_cultivos': len(filas),
    })


def plan(request):
    form = PlanForm(request.GET or None)
    context = {'form': form}
    if form.is_valid():
        cultivo = form.cleaned_data['cultivo']
        context['cultivo'] = cultivo
        if cultivo.perenne or not cultivo.dias_a_cosecha:
            context['calendario_perenne'] = calendario_perenne(cultivo)
            context['meses'] = MESES
        else:
            context['plan'] = plan_cultivo(cultivo, form.cleaned_data['fecha_siembra'], form.cleaned_data['area_ha'])
            indice = indice_estacional(cultivo)
            cosecha = context['plan']['cosecha']
            if indice and cosecha:
                context['indice_cosecha'] = indice['meses'][cosecha.month - 1]
                context['indice'] = indice
    return render(request, 'cultivos/plan.html', context)


def regiones(request):
    zonas = ZonaProduccion.objects.select_related('cultivo')
    por_region = {codigo: [] for codigo, _ in REGIONES}
    for z in zonas:
        por_region[z.region].append(z)
    return render(request, 'cultivos/regiones.html', {
        'regiones': [(nombre, por_region[codigo]) for codigo, nombre in REGIONES],
    })


def precios(request):
    cultivos = Cultivo.objects.all()
    cultivo = None
    if request.GET.get('cultivo'):
        cultivo = Cultivo.objects.filter(pk=request.GET['cultivo']).first()
    if cultivo is None:
        cultivo = cultivos.filter(historial_precios__isnull=False).first() or cultivos.first()

    indice = indice_estacional(cultivo) if cultivo else None
    grafico = None
    if indice:
        grafico = {
            'labels': [m['nombre'][:3] for m in indice['meses']],
            'indices': [m['indice'] for m in indice['meses']],
            'promedios': [float(m['promedio']) if m['promedio'] is not None else None for m in indice['meses']],
        }
    return render(request, 'cultivos/precios.html', {
        'cultivos': cultivos,
        'cultivo': cultivo,
        'indice': indice,
        'grafico': grafico,
        'historial': cultivo.historial_precios.all()[:20] if cultivo else [],
        'form_precio': RegistrarPrecioForm(initial={'cultivo': cultivo, 'fecha': timezone.localdate()}),
        'form_importar': ImportarPreciosForm(),
        'ultima_cenada': HistorialPrecio.objects.filter(fuente=cenada.FUENTE).order_by('-fecha').first(),
        'cenada_url': settings.CENADA_API_URL,
    })


@login_required
@require_POST
def sincronizar_cenada(request):
    resumen = cenada.sincronizar()
    if resumen['nuevos']:
        messages.success(request, f"Se descargaron {resumen['nuevos']} precios nuevos del CENADA "
                                  f"para {resumen['cultivos']} cultivos.")
    elif not resumen['avisos']:
        messages.info(request, 'Los precios del CENADA ya estaban al día.')
    for aviso in resumen['avisos']:
        messages.warning(request, aviso)
    siguiente = request.POST.get('siguiente', '')
    if not url_has_allowed_host_and_scheme(siguiente, allowed_hosts={request.get_host()}):
        siguiente = reverse('precios')
    return redirect(siguiente)


@login_required
@require_POST
def registrar_precio(request):
    form = RegistrarPrecioForm(request.POST)
    if form.is_valid():
        registro = form.save()
        actualizar_precio_actual(registro.cultivo)
        messages.success(request, f'Precio de {registro.cultivo} registrado.')
        return redirect(f"{reverse('precios')}?cultivo={registro.cultivo.pk}")
    for errores in form.errors.values():
        for error in errores:
            messages.error(request, error)
    return redirect('precios')


@login_required
@require_POST
def importar_precios_view(request):
    form = ImportarPreciosForm(request.POST, request.FILES)
    if not form.is_valid():
        for errores in form.errors.values():
            for error in errores:
                messages.error(request, error)
        return redirect('precios')
    cantidad, errores = importar_precios(form.cleaned_data['archivo'], form.cleaned_data['fuente'])
    if errores:
        messages.error(request, 'No se importó nada. Corrija el archivo: ' + ' | '.join(errores))
    else:
        messages.success(request, f'Se importaron {cantidad} precios.')
    return redirect('precios')


def plantilla_precios(request):
    respuesta = HttpResponse(content_type='text/csv; charset=utf-8')
    respuesta['Content-Disposition'] = 'attachment; filename=plantilla_precios.csv'
    respuesta.write('﻿')  # BOM para que Excel lea bien las tildes
    escritor = csv.writer(respuesta)
    escritor.writerow(['fecha', 'cultivo', 'precio', 'fuente'])
    primero = Cultivo.objects.first()
    if primero:
        escritor.writerow([timezone.localdate().isoformat(), primero.nombre, '500', 'PIMA-CENADA'])
    return respuesta


def costos(request):
    if set(request.GET) <= {'cultivo'}:  # llegada desde la ficha: solo preseleccionar el cultivo
        form = CostosForm(initial={'cultivo': request.GET.get('cultivo')})
    else:
        form = CostosForm(request.GET)
    context = {'form': form}
    if form.is_valid():
        cultivo = form.cleaned_data['cultivo']
        indice = indice_estacional(cultivo)
        context.update(cultivo=cultivo, resultado=calcular_costos(cultivo, form.cleaned_data, indice), indice=indice)
    return render(request, 'cultivos/costos.html', context)


def proveedores(request):
    form = FiltroProveedoresForm(request.GET or None)
    lista = Proveedor.objects.all()
    if form.is_valid():
        if form.cleaned_data['servicio']:
            lista = lista.filter(**{form.cleaned_data['servicio']: True})
        if form.cleaned_data['region']:
            lista = lista.filter(region__in=[form.cleaned_data['region'], 'NACIONAL'])
    return render(request, 'cultivos/proveedores.html', {'form': form, 'proveedores': lista})


def estadisticas_api(request):
    cultivos = Cultivo.objects.all()
    return JsonResponse({
        'precios': {
            'labels': [c.nombre for c in cultivos],
            'precios': [float(c.precio or 0) for c in cultivos],
            'cantidades': [c.cantidad for c in cultivos],
        },
        'stats': {
            'total_cultivos': cultivos.count(),
            'precio_promedio': cultivos.aggregate(Avg('precio'))['precio__avg'] or 0,
            'cantidad_total': cultivos.aggregate(Sum('cantidad'))['cantidad__sum'] or 0,
            'precio_maximo': cultivos.aggregate(Max('precio'))['precio__max'] or 0,
        },
    })


def dashboard_completo(request):
    cultivos = Cultivo.objects.all()
    lista = list(cultivos)
    totales = cultivos.aggregate(Avg('precio'), Sum('cantidad'), Max('precio'))
    regiones_principales = Counter(
        z.get_region_display() for z in ZonaProduccion.objects.filter(importancia='PRINCIPAL')
    )
    context = {
        'total_cultivos': len(lista),
        'precio_promedio': round(totales['precio__avg'] or 0, 2),
        'cantidad_total': totales['cantidad__sum'] or 0,
        'precio_maximo': round(totales['precio__max'] or 0, 2),
        'valor_total_inventario': round(sum(c.valor_total for c in lista), 2),
        'regiones': dict(regiones_principales.most_common()),
        'tipos': dict(Counter(c.get_tipo_display() for c in lista)),
        'cultivo_mas_caro': cultivos.exclude(precio__isnull=True).order_by('-precio').first(),
        'top_cultivos': sorted(lista, key=lambda c: c.valor_total, reverse=True)[:5],
        'cultivos_recientes': cultivos.order_by('-id')[:5],
    }
    return render(request, 'dashboard.html', context)


def exportar_excel(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Cultivos'
    ws.append(['Nombre', 'Tipo', 'Zona principal', 'Precio (₡)', 'Unidad', 'Inventario', 'Valor total (₡)',
               'Meses de siembra', 'Meses de cosecha', 'Días a cosecha', 'Altitud', 'Rendimiento/ha'])
    for c in Cultivo.objects.all():
        ws.append([
            c.nombre, c.get_tipo_display(), c.region, float(c.precio) if c.precio else None, c.unidad,
            c.cantidad, float(c.valor_total), c.meses_siembra_texto, c.meses_cosecha_texto,
            c.dias_a_cosecha, c.altitud, float(c.rendimiento_ha) if c.rendimiento_ha else None,
        ])
    respuesta = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    respuesta['Content-Disposition'] = 'attachment; filename=cultivos.xlsx'
    wb.save(respuesta)
    return respuesta


def comparar_cultivos(request):
    cultivos = Cultivo.objects.all()
    cultivo1 = cultivos.filter(id=request.GET.get('cultivo1')).first() if request.GET.get('cultivo1') else None
    cultivo2 = cultivos.filter(id=request.GET.get('cultivo2')).first() if request.GET.get('cultivo2') else None
    filas = []
    if cultivo1 and cultivo2:
        def fila(etiqueta, funcion):
            filas.append((etiqueta, funcion(cultivo1), funcion(cultivo2)))
        fila('Tipo', lambda c: c.get_tipo_display())
        fila('Precio actual', lambda c: f'₡{c.precio:,.2f} / {c.unidad}' if c.precio else 'Sin registrar')
        fila('Meses de siembra', lambda c: c.meses_siembra_texto)
        fila('Meses de cosecha', lambda c: c.meses_cosecha_texto)
        fila('Días a cosecha', lambda c: 'Perenne' if c.perenne else (c.dias_a_cosecha or '—'))
        fila('Altitud', lambda c: c.altitud or '—')
        fila('Rendimiento de referencia', lambda c: f'{c.rendimiento_ha:,.0f} {c.unidad}/ha' if c.rendimiento_ha else '—')
        fila('Ingreso bruto estimado por ha', lambda c: f'₡{c.precio * c.rendimiento_ha:,.0f}'
             if c.precio and c.rendimiento_ha else '—')
        fila('Regiones principales', lambda c: ', '.join(
            z.get_region_display() for z in c.zonas.all() if z.importancia == 'PRINCIPAL') or '—')
    return render(request, 'cultivos/comparar.html', {
        'cultivos': cultivos, 'cultivo1': cultivo1, 'cultivo2': cultivo2, 'filas': filas,
    })
