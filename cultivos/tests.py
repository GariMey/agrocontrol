import io
from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .forms import CostosForm
from .models import Cultivo, HistorialPrecio, _meses_texto
from .servicios import calcular_costos, importar_precios, indice_estacional, plan_cultivo


class GuiaTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('cargar_guia', stdout=io.StringIO())
        cls.cebolla = Cultivo.objects.get(nombre='cebolla')


class MesesTextoTests(TestCase):
    def test_respeta_cruce_de_anio(self):
        self.assertEqual(_meses_texto([1, 2, 11, 12]), 'Nov, Dic, Ene, Feb')
        self.assertEqual(_meses_texto([2, 3, 4, 5]), 'Feb, Mar, Abr, May')
        self.assertEqual(_meses_texto(list(range(1, 13))), 'Todo el año')
        self.assertEqual(_meses_texto([]), '—')


class CargarGuiaTests(GuiaTestCase):
    def test_no_sobrescribe_ediciones(self):
        self.cebolla.riego = 'Mi propio plan de riego'
        self.cebolla.save()
        call_command('cargar_guia', stdout=io.StringIO())
        self.cebolla.refresh_from_db()
        self.assertEqual(self.cebolla.riego, 'Mi propio plan de riego')
        self.assertEqual(Cultivo.objects.filter(nombre__iexact='cebolla').count(), 1)


class IndiceEstacionalTests(GuiaTestCase):
    def test_calculo(self):
        # Enero a ₡600 y julio a ₡400 durante dos años → promedio 500
        for anio in (2024, 2025):
            HistorialPrecio.objects.create(cultivo=self.cebolla, fecha=date(anio, 1, 10), precio=600)
            HistorialPrecio.objects.create(cultivo=self.cebolla, fecha=date(anio, 7, 10), precio=400)
        indice = indice_estacional(self.cebolla)
        self.assertEqual(indice['general'], Decimal('500.00'))
        self.assertEqual(indice['meses'][0]['indice'], 120.0)
        self.assertEqual(indice['meses'][6]['indice'], 80.0)
        self.assertIsNone(indice['meses'][3]['indice'])
        self.assertEqual(indice['mejor']['nombre'], 'Enero')
        self.assertEqual(indice['meses_faltantes'], 10)

    def test_sin_datos(self):
        self.assertIsNone(indice_estacional(self.cebolla))


class PlanTests(GuiaTestCase):
    def test_fechas_y_epoca(self):
        plan = plan_cultivo(self.cebolla, date(2026, 12, 1), area_ha=2)
        self.assertEqual(plan['cosecha'], date(2027, 4, 10))
        self.assertFalse(plan['fuera_de_epoca'])
        self.assertEqual(plan['produccion'], Decimal('70000'))
        riego = next(t for t in plan['tareas'] if t['labor'].tipo == 'RIEGO')
        self.assertIn('época seca', riego['nota'])

    def test_fuera_de_epoca(self):
        self.assertTrue(plan_cultivo(self.cebolla, date(2026, 7, 1))['fuera_de_epoca'])


class CostosTests(GuiaTestCase):
    def test_precio_minimo_y_sugerido(self):
        form = CostosForm({'cultivo': self.cebolla.pk, 'area_ha': '1', 'rendimiento_ha': '10000',
                           'merma_pct': '0', 'margen_pct': '25', 'semilla': '1000000', 'mano_obra': '1500000'})
        self.assertTrue(form.is_valid(), form.errors)
        r = calcular_costos(self.cebolla, form.cleaned_data)
        self.assertEqual(r['costo_unitario'], Decimal('250.00'))
        self.assertEqual(r['precio_sugerido'], Decimal('312.50'))
        self.assertEqual(r['ganancia_actual'], Decimal('2500000.00'))  # (500 - 250) × 10 000


class ImportarTests(GuiaTestCase):
    def test_csv_valido(self):
        archivo = SimpleUploadedFile('p.csv', 'fecha;cultivo;precio\n15/03/2025;Cebolla;1.250,50\n2025-04-01;CEBOLLA;700\n'.encode())
        cantidad, errores = importar_precios(archivo, 'PIMA')
        self.assertEqual((cantidad, errores), (2, []))
        self.cebolla.refresh_from_db()
        self.assertEqual(self.cebolla.precio, Decimal('700'))  # el más reciente

    def test_errores_no_importan_nada(self):
        archivo = SimpleUploadedFile('p.csv', b'fecha,cultivo,precio\n2025-01-01,cebolla,500\n2025-01-02,kiwi,300\n')
        cantidad, errores = importar_precios(archivo)
        self.assertEqual(cantidad, 0)
        self.assertIn('kiwi', errores[0])
        self.assertFalse(HistorialPrecio.objects.exists())


class VistasTests(GuiaTestCase):
    def test_paginas_responden(self):
        urls = ['inicio', 'lista_cultivos', 'calendario_siembra', 'plan', 'regiones', 'precios', 'costos',
                'proveedores', 'dashboard_completo', 'comparar_cultivos', 'exportar_excel', 'plantilla_precios']
        for nombre in urls:
            with self.subTest(nombre):
                self.assertEqual(self.client.get(reverse(nombre)).status_code, 200)
        self.assertEqual(self.client.get(reverse('detalle_cultivo', args=[self.cebolla.pk])).status_code, 200)

    def test_vistas_con_datos(self):
        cafe = Cultivo.objects.get(nombre='Café')
        HistorialPrecio.objects.create(cultivo=self.cebolla, fecha=date(2025, 1, 1), precio=500)
        consultas = [
            reverse('plan') + f'?cultivo={self.cebolla.pk}&fecha_siembra=2026-12-01&area_ha=1',
            reverse('plan') + f'?cultivo={cafe.pk}&fecha_siembra=2026-05-01',
            reverse('precios') + f'?cultivo={self.cebolla.pk}',
            reverse('costos') + f'?cultivo={self.cebolla.pk}&area_ha=1&merma_pct=10&margen_pct=25&semilla=500000',
            reverse('comparar_cultivos') + f'?cultivo1={self.cebolla.pk}&cultivo2={cafe.pk}',
            reverse('lista_cultivos') + '?mes_siembra=12&region=CENTRAL_ORIENTAL',
            reverse('buscar_cultivos') + '?q=papa',
        ]
        for url in consultas:
            with self.subTest(url):
                respuesta = self.client.get(url, follow=True)
                self.assertEqual(respuesta.status_code, 200)

    def test_registrar_precio_requiere_login(self):
        datos = {'cultivo': self.cebolla.pk, 'fecha': '2025-05-01', 'precio': '450', 'fuente': 'feria'}
        self.assertEqual(self.client.get(reverse('registrar_precio')).status_code, 302)
        self.client.post(reverse('registrar_precio'), datos)
        self.assertFalse(HistorialPrecio.objects.exists())

        User.objects.create_superuser('admin', 'a@a.com', 'clave-segura-123')
        self.client.login(username='admin', password='clave-segura-123')
        self.client.post(reverse('registrar_precio'), datos)
        self.assertEqual(HistorialPrecio.objects.count(), 1)
