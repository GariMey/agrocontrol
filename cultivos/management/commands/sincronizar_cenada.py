"""Descarga los precios nuevos del CENADA para los cultivos vinculados."""
from django.core.management.base import BaseCommand

from cultivos.cenada import sincronizar


class Command(BaseCommand):
    help = 'Sincroniza los precios mayoristas del CENADA (API de boletines PIMA).'

    def handle(self, *args, **options):
        resumen = sincronizar()
        for aviso in resumen['avisos']:
            self.stderr.write(self.style.WARNING(aviso))
        self.stdout.write(self.style.SUCCESS(
            f"CENADA: {resumen['nuevos']} precios nuevos en {resumen['cultivos']} cultivos."
        ))
