"""Constantes agrícolas para Costa Rica."""

MESES = [
    (1, 'Enero'), (2, 'Febrero'), (3, 'Marzo'), (4, 'Abril'),
    (5, 'Mayo'), (6, 'Junio'), (7, 'Julio'), (8, 'Agosto'),
    (9, 'Setiembre'), (10, 'Octubre'), (11, 'Noviembre'), (12, 'Diciembre'),
]
NOMBRE_MES = dict(MESES)
MES_CORTO = {n: nombre[:3] for n, nombre in MESES}

# Regiones de las Direcciones Regionales del MAG
REGIONES = [
    ('CENTRAL_OCCIDENTAL', 'Central Occidental'),
    ('CENTRAL_ORIENTAL', 'Central Oriental'),
    ('CENTRAL_SUR', 'Central Sur'),
    ('CHOROTEGA', 'Chorotega (Guanacaste)'),
    ('PACIFICO_CENTRAL', 'Pacífico Central'),
    ('BRUNCA', 'Brunca (Zona Sur)'),
    ('HUETAR_CARIBE', 'Huetar Caribe'),
    ('HUETAR_NORTE', 'Huetar Norte'),
]

# Pacífico y Valle Central. En el Caribe y la Zona Norte llueve casi todo el año.
MESES_EPOCA_SECA = {12, 1, 2, 3, 4}


def epoca(mes):
    """'seca' o 'lluviosa' según el mes (patrón del Pacífico y Valle Central)."""
    return 'seca' if mes in MESES_EPOCA_SECA else 'lluviosa'
