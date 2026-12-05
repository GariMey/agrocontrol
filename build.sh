#!/usr/bin/env bash
# Script de construcción para Render
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate

# Carga la guía de cultivos y el directorio de instituciones.
# Solo crea lo que falta: no sobrescribe lo editado en el admin.
python manage.py cargar_guia

# Precios del CENADA. Si la API no responde, el despliegue continúa igual.
python manage.py sincronizar_cenada || echo "Aviso: no se pudieron sincronizar los precios del CENADA"
