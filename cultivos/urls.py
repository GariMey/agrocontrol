# cultivos/urls.py
from django.urls import path

from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('cultivos/', views.lista_cultivos, name='lista_cultivos'),
    path('cultivos/<int:pk>/', views.detalle_cultivo, name='detalle_cultivo'),
    path('calendario/', views.calendario_siembra, name='calendario_siembra'),
    path('plan/', views.plan, name='plan'),
    path('regiones/', views.regiones, name='regiones'),
    path('precios/', views.precios, name='precios'),
    path('precios/registrar/', views.registrar_precio, name='registrar_precio'),
    path('precios/sincronizar/', views.sincronizar_cenada, name='sincronizar_cenada'),
    path('precios/importar/', views.importar_precios_view, name='importar_precios'),
    path('precios/plantilla.csv', views.plantilla_precios, name='plantilla_precios'),
    path('costos/', views.costos, name='costos'),
    path('proveedores/', views.proveedores, name='proveedores'),
    path('dashboard/', views.dashboard_completo, name='dashboard_completo'),
    path('comparar/', views.comparar_cultivos, name='comparar_cultivos'),
    path('exportar/', views.exportar_excel, name='exportar_excel'),
    path('buscar/', views.buscar_cultivos, name='buscar_cultivos'),
    path('api/estadisticas/', views.estadisticas_api, name='estadisticas_api'),
]
