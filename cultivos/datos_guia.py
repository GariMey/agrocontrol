"""
Datos de referencia agronómica para Costa Rica.

Son valores generales y aproximados para orientar la planificación. Las fechas, dosis y
productos concretos deben ajustarse con la Agencia de Extensión del MAG de cada zona, el
análisis de suelo y la etiqueta de productos registrados ante el SFE.

Labores:
  - cultivos de ciclo: (tipo, dia_inicio, dia_fin, frecuencia_dias, descripción)
    días contados desde la siembra o el trasplante; negativos = antes de sembrar.
  - cultivos perennes: (tipo, [meses], descripción)
"""

TODO_EL_ANO = list(range(1, 13))

SFE = 'Use solo productos registrados ante el SFE para este cultivo y respete el período de carencia.'

CULTIVOS = [
    {
        'nombre': 'cebolla', 'cenada_producto': 'cebolla-seca-amarilla-suelta', 'tipo': 'VERDURA', 'region': 'Cartago',
        'precio': '500.00', 'cantidad': 35788, 'unidad': 'kg',
        'meses_siembra': [11, 12, 1, 2], 'meses_cosecha': [3, 4, 5, 6],
        'dias_a_cosecha': 130, 'altitud': '1200–2500 msnm',
        'rendimiento_ha': 35000,
        'riego': 'Riegos frecuentes y ligeros (cada 2–3 días en época seca). La etapa crítica es el '
                 'engrose del bulbo. Suspenda el riego 15–20 días antes de cosechar para que el bulbo cure bien.',
        'fertilizacion': 'Fertilización de fondo alta en fósforo al trasplante y abonos nitrogenados y '
                         'potásicos fraccionados cada 15 días hasta el inicio del bulbo. Dosis según análisis de suelo.',
        'plagas': 'Trips, mancha púrpura (Alternaria) y mildiu velloso. Monitoreo semanal; fungicida '
                  'preventivo con lluvia o neblina; rote ingredientes activos. ' + SFE,
        'zonas': [('CENTRAL_ORIENTAL', 'Cartago: Tierra Blanca, Llano Grande, Cot, Pacayas', 'PRINCIPAL')],
        'labores': [
            ('PREPARACION', -45, -1, None, 'Almácigo en eras unos 45 días antes del trasplante. Prepare el terreno '
                                           '(arado, rastra, camas) y aplique enmiendas según el análisis de suelo.'),
            ('SIEMBRA', 0, None, None, 'Trasplante a camas, unos 10 cm entre plantas.'),
            ('FERTILIZACION', 0, None, None, 'Fertilización de fondo (fórmula alta en fósforo).'),
            ('RIEGO', 0, 115, 3, 'Riego ligero y frecuente; no deje secar el suelo durante el engrose del bulbo.'),
            ('MALEZAS', 15, 60, 20, 'Deshierba o herbicida selectivo; la cebolla compite mal con malezas.'),
            ('FUMIGACION', 15, 120, 7, 'Revise trips y manchas en hoja cada semana; aplique preventivo con lluvia.'),
            ('FERTILIZACION', 30, 75, 15, 'Abonos nitrogenados y potásicos fraccionados.'),
            ('COSECHA', 120, 140, None, 'Coseche cuando 50–70 % de las plantas tengan el cuello doblado; cure al sol 5–10 días.'),
        ],
    },
    {
        'nombre': 'Papa', 'cenada_producto': 'papa-blanca-primera', 'tipo': 'TUBERCULO', 'region': 'Cartago',
        'precio': '700.00', 'cantidad': 1679, 'unidad': 'kg',
        'meses_siembra': [3, 4, 5, 8, 9], 'meses_cosecha': [6, 7, 8, 11, 12, 1],
        'dias_a_cosecha': 110, 'altitud': '1400–3000 msnm',
        'rendimiento_ha': 25000,
        'riego': 'Mantenga humedad constante durante la tuberización (40–80 días). Evite encharcamientos, '
                 'que favorecen pudriciones.',
        'fertilizacion': 'Fertilización de fondo al surco y una segunda aplicación junto con la aporca. '
                         'Muchos suelos de Cartago necesitan encalado: confírmelo con un análisis de suelo.',
        'plagas': 'Tizón tardío (Phytophthora infestans) es la principal enfermedad: fungicida preventivo '
                  'cada 5–7 días con lluvia o neblina. Polilla guatemalteca: trampas y aporca alta. '
                  'Use semilla certificada. ' + SFE,
        'zonas': [
            ('CENTRAL_ORIENTAL', 'Cartago: Pacayas, Tierra Blanca, Cot, Potrero Cerrado, Llano Grande', 'PRINCIPAL'),
            ('CENTRAL_OCCIDENTAL', 'Zarcero y partes altas de Alajuela', 'PRINCIPAL'),
        ],
        'labores': [
            ('PREPARACION', -30, -1, None, 'Arado y surcado; encalado si el análisis de suelo lo indica.'),
            ('SIEMBRA', 0, None, None, 'Siembra de tubérculo-semilla certificado.'),
            ('FERTILIZACION', 0, None, None, 'Fertilización de fondo al surco.'),
            ('RIEGO', 0, 90, 5, 'Riego si no llueve; crítico entre los 40 y 80 días.'),
            ('FUMIGACION', 15, 95, 6, 'Fungicida preventivo contra tizón tardío; más frecuente en época lluviosa.'),
            ('FERTILIZACION', 30, 45, None, 'Segunda fertilización junto con la aporca.'),
            ('OTRA', 30, 45, None, 'Aporca: arrimar tierra a la planta para proteger los tubérculos de la polilla.'),
            ('OTRA', 95, 100, None, 'Corte del follaje 10–15 días antes de cosechar para que la piel firme.'),
            ('COSECHA', 105, 120, None, 'Cosecha con suelo seco; evite golpes y exposición al sol.'),
        ],
    },
    {
        'nombre': 'Café', 'tipo': 'GRANO', 'region': 'Valle Central, Tarrazú',
        'precio': '1700.00', 'cantidad': 71570, 'unidad': 'kg', 'perenne': True,
        'meses_siembra': [5, 6], 'meses_cosecha': [10, 11, 12, 1, 2],
        'altitud': '800–1700 msnm (mejor calidad sobre 1200)',
        'riego': 'Generalmente se cultiva sin riego. La época seca favorece una floración uniforme al volver las lluvias.',
        'fertilizacion': '2–3 fertilizaciones al año durante la época lluviosa (mayo–octubre), según análisis de suelo y foliar.',
        'plagas': 'Roya y ojo de gallo en época lluviosa: fungicidas preventivos y regulación de sombra. '
                  'Broca: trampas y recolección de granos caídos (repela). ' + SFE,
        'zonas': [
            ('CENTRAL_SUR', 'Los Santos: Tarrazú, Dota, León Cortés', 'PRINCIPAL'),
            ('CENTRAL_OCCIDENTAL', 'Naranjo, Grecia, Poás, Atenas, Palmares, San Ramón', 'PRINCIPAL'),
            ('BRUNCA', 'Coto Brus, Pérez Zeledón', 'PRINCIPAL'),
            ('CENTRAL_ORIENTAL', 'Turrialba', 'SECUNDARIA'),
        ],
        'labores': [
            ('SIEMBRA', [5, 6], 'Plantación de almácigo al establecerse las lluvias.'),
            ('OTRA', [2, 3, 4], 'Poda y deshija después de la cosecha.'),
            ('FERTILIZACION', [5, 6, 8, 9], 'Primera fertilización al entrar las lluvias; segunda en agosto–setiembre.'),
            ('FUMIGACION', [5, 6, 7, 8, 9, 10], 'Fungicida preventivo contra roya y ojo de gallo; monitoreo de broca.'),
            ('MALEZAS', [5, 7, 9], 'Control de malezas (chapia o herbicida) en época lluviosa.'),
            ('COSECHA', [10, 11, 12, 1, 2], 'Recolección de grano maduro (rojo).'),
        ],
    },
    {
        'nombre': 'Zanahoria', 'cenada_producto': 'zanahoria-primera', 'tipo': 'VERDURA', 'region': 'Cartago (Oreamuno, Zarcero)',
        'precio': '500.00', 'cantidad': 45000, 'unidad': 'kg',
        'meses_siembra': TODO_EL_ANO, 'meses_cosecha': TODO_EL_ANO,
        'dias_a_cosecha': 110, 'altitud': '1400–3000 msnm',
        'rendimiento_ha': 35000,
        'riego': 'Humedad uniforme. El riego irregular provoca rajaduras y raíces deformes. Cada 3 días en época seca.',
        'fertilizacion': 'Fertilización de fondo y una aplicación de nitrógeno y potasio a los 30–45 días. '
                         'Evite estiércol fresco (deforma las raíces).',
        'plagas': 'Tizón foliar (Alternaria, Cercospora) con lluvia; nematodos en suelos con historial: '
                  'haga análisis nematológico antes de sembrar. ' + SFE,
        'zonas': [
            ('CENTRAL_ORIENTAL', 'Cartago: Pacayas, Tierra Blanca, Llano Grande, Cipreses', 'PRINCIPAL'),
            ('CENTRAL_OCCIDENTAL', 'Zarcero', 'SECUNDARIA'),
        ],
        'labores': [
            ('PREPARACION', -20, -1, None, 'Suelo suelto y profundo, camas altas sin terrones ni piedras.'),
            ('SIEMBRA', 0, None, None, 'Siembra directa a chorro.'),
            ('FERTILIZACION', 0, None, None, 'Fertilización de fondo.'),
            ('RIEGO', 0, 100, 3, 'Riego regular; no deje secar el suelo.'),
            ('MALEZAS', 10, 45, 15, 'Las primeras 6 semanas son críticas.'),
            ('OTRA', 20, 30, None, 'Raleo: deje una planta cada 4–5 cm.'),
            ('FERTILIZACION', 30, 45, None, 'Nitrógeno y potasio.'),
            ('FUMIGACION', 30, 100, 10, 'Revise manchas en hoja; fungicida preventivo con lluvia.'),
            ('COSECHA', 100, 120, None, 'Cosecha cuando la raíz alcanza el tamaño comercial.'),
        ],
    },
    {
        'nombre': 'Arroz', 'tipo': 'GRANO', 'region': 'Guanacaste, Zona Norte',
        'precio': '800.00', 'cantidad': 45, 'unidad': 'kg',
        'meses_siembra': [5, 6, 12, 1], 'meses_cosecha': [9, 10, 11, 4, 5],
        'dias_a_cosecha': 120, 'altitud': '0–600 msnm',
        'rendimiento_ha': 4000,
        'riego': 'En secano depende de la lluvia (siembra mayo–junio). Con riego (Guanacaste) se siembra también '
                 'en época seca: lámina de agua constante desde el macollamiento y drenaje 15 días antes de cosechar.',
        'fertilizacion': 'Fertilización de fondo y nitrógeno fraccionado a los 20, 40 y 60 días.',
        'plagas': 'Sogata (transmite el virus de la hoja blanca) en plántula; Pyricularia en hoja y cuello de '
                  'panícula; chinche en llenado de grano. Control temprano de malezas y arroz rojo. ' + SFE,
        'zonas': [
            ('CHOROTEGA', 'Liberia, Carrillo, Bagaces, Cañas (con riego)', 'PRINCIPAL'),
            ('PACIFICO_CENTRAL', 'Parrita, Quepos', 'PRINCIPAL'),
            ('BRUNCA', 'Osa, Golfito, Corredores', 'PRINCIPAL'),
            ('HUETAR_NORTE', 'Upala, Los Chiles', 'SECUNDARIA'),
        ],
        'labores': [
            ('PREPARACION', -30, -1, None, 'Preparación y nivelación del terreno; use semilla certificada.'),
            ('SIEMBRA', 0, None, None, 'Siembra al inicio de lluvias (secano) o según el turno de riego.'),
            ('FERTILIZACION', 0, None, None, 'Fertilización de fondo.'),
            ('MALEZAS', 0, 40, None, 'Herbicida preemergente y postemergente; los primeros 40 días son críticos.'),
            ('FUMIGACION', 15, 90, 10, 'Sogata en plántula; Pyricularia y chinche desde floración.'),
            ('FERTILIZACION', 20, 60, 20, 'Nitrógeno fraccionado (20, 40 y 60 días).'),
            ('RIEGO', 20, 105, None, 'Solo con riego: lámina constante; drene 15 días antes de cosechar.'),
            ('COSECHA', 115, 130, None, 'Coseche con 20–24 % de humedad en el grano.'),
        ],
    },
    {
        'nombre': 'Frijol rojo', 'tipo': 'LEGUMBRE', 'region': 'Brunca, Guanacaste',
        'precio': '1200.00', 'cantidad': 20000, 'unidad': 'kg',
        'meses_siembra': [5, 9, 10, 11, 12], 'meses_cosecha': [7, 8, 12, 1, 2],
        'dias_a_cosecha': 80, 'altitud': '200–1200 msnm',
        'rendimiento_ha': 800,
        'riego': 'Normalmente se cultiva sin riego. Siembra de "postrera" (setiembre–diciembre) para cosechar en '
                 'época seca. Si falta lluvia en floración (30–45 días), dé riego suplementario.',
        'fertilizacion': 'Fertilización de fondo y una aplicación a los 20–25 días.',
        'plagas': 'Crisomélidos (vaquitas) y mosca blanca (virus del mosaico dorado) en etapa temprana; mustia '
                  'hilachosa y antracnosis con lluvia; babosa en siembras de postrera. ' + SFE,
        'zonas': [
            ('BRUNCA', 'Pérez Zeledón, Buenos Aires', 'PRINCIPAL'),
            ('HUETAR_NORTE', 'Upala, Los Chiles, Guatuso', 'PRINCIPAL'),
            ('CHOROTEGA', 'Guanacaste', 'SECUNDARIA'),
        ],
        'labores': [
            ('PREPARACION', -15, -1, None, 'Preparación del terreno o siembra en espeque.'),
            ('SIEMBRA', 0, None, None, 'Siembra con semilla sana o certificada.'),
            ('FERTILIZACION', 0, None, None, 'Fertilización de fondo.'),
            ('FUMIGACION', 10, 60, 7, 'Vaquitas y mosca blanca al inicio; mustia y antracnosis si llueve.'),
            ('MALEZAS', 10, 30, 15, 'Mantenga limpio hasta el cierre del cultivo.'),
            ('FERTILIZACION', 20, 25, None, 'Segunda fertilización.'),
            ('RIEGO', 30, 45, None, 'Riego suplementario en floración si no llueve.'),
            ('COSECHA', 75, 90, None, 'Arranca cuando las vainas están secas; seque al sol antes de aporrear.'),
        ],
    },
    {
        'nombre': 'Naranja', 'tipo': 'FRUTA', 'region': 'San Carlos, Zona Norte',
        'precio': '400.00', 'cantidad': 70000, 'unidad': 'Unidad', 'cenada_producto': 'naranja-dulce', 'perenne': True,
        'meses_siembra': [5, 6], 'meses_cosecha': [10, 11, 12, 1, 2, 3],
        'altitud': '0–1200 msnm',
        'riego': 'Riego en época seca para plantaciones jóvenes y durante floración y cuaje.',
        'fertilizacion': '3 aplicaciones al año en época lluviosa, según análisis de suelo y foliar.',
        'plagas': 'Huanglongbing (HLB): vigile el psílido Diaphorina citri y reporte síntomas al SFE. '
                  'Ácaros, mosca de la fruta y gomosis (Phytophthora). Use plantas de vivero certificado. ' + SFE,
        'zonas': [('HUETAR_NORTE', 'Los Chiles, Upala, Guatuso, San Carlos', 'PRINCIPAL')],
        'labores': [
            ('SIEMBRA', [5, 6], 'Plantación al inicio de las lluvias.'),
            ('RIEGO', [1, 2, 3, 4], 'Riego en época seca (plantaciones jóvenes, floración y cuaje).'),
            ('OTRA', [3, 4], 'Poda de formación y sanitaria.'),
            ('FERTILIZACION', [5, 8, 10], 'Fertilización en época lluviosa.'),
            ('MALEZAS', [5, 7, 9, 11], 'Rodaja limpia alrededor del árbol.'),
            ('FUMIGACION', TODO_EL_ANO, 'Monitoreo mensual del psílido (HLB), ácaros y mosca de la fruta.'),
            ('COSECHA', [10, 11, 12, 1, 2, 3], 'Cosecha principal.'),
        ],
    },
    # ---- Cultivos comunes agregados a la guía ----
    {
        'nombre': 'Tomate', 'cenada_producto': 'tomate-primera', 'tipo': 'VERDURA', 'region': 'Valle Central Occidental',
        'unidad': 'kg', 'meses_siembra': [11, 12, 1, 2], 'meses_cosecha': [2, 3, 4, 5],
        'dias_a_cosecha': 75, 'altitud': '0–1800 msnm',
        'rendimiento_ha': 45000,
        'descripcion': 'A campo abierto conviene sembrar en época seca con riego (menos enfermedades). '
                       'Bajo invernadero se produce todo el año.',
        'riego': 'Riego por goteo recomendado; diario o cada 2 días en época seca. La falta de agua causa pudrición apical.',
        'fertilizacion': 'Fertirriego o aplicaciones semanales; aumente el potasio desde el cuaje del fruto.',
        'plagas': 'Mosca blanca (transmite virus) desde el trasplante; tizón tardío y Alternaria con lluvia; '
                  'gusano del fruto en fructificación. ' + SFE,
        'zonas': [
            ('CENTRAL_OCCIDENTAL', 'Grecia, Sarchí, Naranjo, San Ramón, Zarcero', 'PRINCIPAL'),
            ('CENTRAL_ORIENTAL', 'Cartago', 'SECUNDARIA'),
        ],
        'labores': [
            ('PREPARACION', -30, -1, None, 'Almácigo en bandejas (25–30 días); camas con cobertura plástica.'),
            ('SIEMBRA', 0, None, None, 'Trasplante.'),
            ('RIEGO', 0, 150, 2, 'Riego por goteo; diario en época seca.'),
            ('FERTILIZACION', 0, 150, 7, 'Fertirriego o aplicación semanal.'),
            ('FUMIGACION', 0, 150, 7, 'Monitoreo semanal de mosca blanca, tizón y gusano del fruto.'),
            ('OTRA', 15, 30, None, 'Tutorado (estacas y mecate) y poda semanal de chupones.'),
            ('COSECHA', 75, 150, 4, 'Cortes 1–2 veces por semana.'),
        ],
    },
    {
        'nombre': 'Chile dulce', 'tipo': 'VERDURA', 'region': 'Valle Central Occidental',
        'unidad': 'Caja plástica', 'cenada_producto': 'chile-dulce-primera', 'meses_siembra': [11, 12, 1, 2], 'meses_cosecha': [2, 3, 4, 5, 6],
        'dias_a_cosecha': 90, 'altitud': '0–1800 msnm',
        'riego': 'Riego por goteo; cada 2 días en época seca. Sensible al encharcamiento.',
        'fertilizacion': 'Fertilización de fondo y aplicaciones cada 15 días; más potasio en fructificación.',
        'plagas': 'Picudo del chile (perfora el fruto), trips, ácaros, mosca blanca y antracnosis. ' + SFE,
        'zonas': [
            ('CENTRAL_OCCIDENTAL', 'Grecia, Sarchí, Zarcero, Naranjo', 'PRINCIPAL'),
            ('CENTRAL_ORIENTAL', 'Cartago', 'SECUNDARIA'),
        ],
        'labores': [
            ('PREPARACION', -35, -1, None, 'Almácigo en bandejas (30–35 días).'),
            ('SIEMBRA', 0, None, None, 'Trasplante.'),
            ('RIEGO', 0, 180, 2, 'Riego por goteo.'),
            ('FERTILIZACION', 0, 180, 15, 'Fertilización fraccionada.'),
            ('FUMIGACION', 7, 180, 7, 'Revise picudo, trips y ácaros cada semana.'),
            ('OTRA', 20, 35, None, 'Tutorado.'),
            ('COSECHA', 90, 180, 7, 'Cortes semanales.'),
        ],
    },
    {
        'nombre': 'Maíz', 'tipo': 'GRANO', 'region': 'Zona Sur, Guanacaste',
        'unidad': 'kg', 'meses_siembra': [5, 6, 8, 9], 'meses_cosecha': [9, 10, 11, 12, 1],
        'dias_a_cosecha': 120, 'altitud': '0–1500 msnm',
        'rendimiento_ha': 3000,
        'descripcion': 'Siembra de "primera" (mayo–junio) y de "postrera" (agosto–setiembre). '
                       'Elote a los 75–85 días; grano seco a los 110–130 días.',
        'riego': 'Normalmente sin riego. La floración (50–70 días) es la etapa más sensible a la falta de agua.',
        'fertilizacion': 'Fertilización de fondo y nitrógeno a los 25 y 45 días.',
        'plagas': 'Gusano cogollero: revise cogollos y aplique si más del 20 % de plantas tienen daño. '
                  'Chicharrita y mancha de asfalto con lluvia. ' + SFE,
        'zonas': [
            ('BRUNCA', 'Pérez Zeledón, Buenos Aires', 'PRINCIPAL'),
            ('CHOROTEGA', 'Península de Nicoya', 'PRINCIPAL'),
            ('HUETAR_NORTE', 'Upala', 'SECUNDARIA'),
        ],
        'labores': [
            ('PREPARACION', -15, -1, None, 'Preparación del terreno.'),
            ('SIEMBRA', 0, None, None, 'Siembra.'),
            ('FERTILIZACION', 0, None, None, 'Fertilización de fondo.'),
            ('FUMIGACION', 10, 45, 7, 'Revise gusano cogollero cada semana.'),
            ('MALEZAS', 10, 40, 15, 'Control de malezas.'),
            ('FERTILIZACION', 25, 45, 20, 'Nitrógeno.'),
            ('RIEGO', 50, 70, None, 'Riego suplementario en floración si no llueve.'),
            ('COSECHA', 75, 85, None, 'Elote.'),
            ('COSECHA', 110, 130, None, 'Grano seco.'),
        ],
    },
    {
        'nombre': 'Yuca', 'cenada_producto': 'yuca-parafinada', 'tipo': 'TUBERCULO', 'region': 'Zona Norte',
        'unidad': 'kg', 'meses_siembra': [4, 5, 6, 7, 8, 9, 10], 'meses_cosecha': TODO_EL_ANO,
        'dias_a_cosecha': 300, 'altitud': '0–800 msnm',
        'rendimiento_ha': 20000,
        'riego': 'Generalmente sin riego; solo en el establecimiento si no llueve. Evite el encharcamiento.',
        'fertilizacion': 'Una o dos aplicaciones entre los 30 y 60 días.',
        'plagas': 'Mosca blanca, ácaros y gusano cachón; superalargamiento con lluvia; pudrición de raíz '
                  'en suelos mal drenados. Use estacas de plantas sanas. ' + SFE,
        'zonas': [
            ('HUETAR_NORTE', 'San Carlos (Pital, Aguas Zarcas), Los Chiles, Upala, Guatuso', 'PRINCIPAL'),
            ('HUETAR_CARIBE', 'Pococí, Guácimo', 'SECUNDARIA'),
        ],
        'labores': [
            ('PREPARACION', -30, -1, None, 'Camellones; estacas de 20 cm de plantas sanas.'),
            ('SIEMBRA', 0, None, None, 'Siembra de estacas.'),
            ('RIEGO', 0, 30, None, 'Solo si no llueve durante el establecimiento.'),
            ('MALEZAS', 15, 90, 30, 'Los primeros 3 meses son críticos.'),
            ('FERTILIZACION', 30, 60, 30, 'Fertilización.'),
            ('FUMIGACION', 30, 240, 30, 'Monitoreo mensual de mosca blanca, ácaros y gusano cachón.'),
            ('COSECHA', 270, 330, None, 'Cosecha a los 9–11 meses.'),
        ],
    },
    {
        'nombre': 'Piña', 'tipo': 'FRUTA', 'region': 'Zona Norte, Caribe',
        'unidad': 'Unidad', 'cenada_producto': 'pina-mediana', 'meses_siembra': TODO_EL_ANO, 'meses_cosecha': TODO_EL_ANO,
        'dias_a_cosecha': 450, 'altitud': '0–600 msnm',
        'rendimiento_ha': 60000,  # frutas por hectárea
        'descripcion': 'Se produce todo el año gracias a la inducción floral (forza).',
        'riego': 'Generalmente sin riego en el Caribe y la Zona Norte. Lo importante es el drenaje: camas altas y canales.',
        'fertilizacion': 'Aplicaciones cada 3–4 semanas hasta la inducción floral, según análisis de suelo (pH ideal 4,5–5,5).',
        'plagas': 'Cochinilla (marchitez) y hormigas; sinfílidos; Phytophthora con exceso de agua. '
                  'Maneje el rastrojo para no criar mosca del establo. ' + SFE,
        'zonas': [
            ('HUETAR_NORTE', 'San Carlos (Pital), Los Chiles, Guatuso, Sarapiquí', 'PRINCIPAL'),
            ('HUETAR_CARIBE', 'Pococí, Guácimo, Siquirres', 'PRINCIPAL'),
            ('BRUNCA', 'Buenos Aires', 'SECUNDARIA'),
        ],
        'labores': [
            ('PREPARACION', -60, -1, None, 'Camas altas y drenajes; análisis de suelo.'),
            ('SIEMBRA', 0, None, None, 'Siembra de hijos o coronas seleccionados por peso.'),
            ('FERTILIZACION', 30, 270, 25, 'Fertilización foliar o al suelo hasta la inducción.'),
            ('FUMIGACION', 0, 420, 30, 'Monitoreo mensual de cochinilla, sinfílidos y pudriciones.'),
            ('OTRA', 270, 300, None, 'Inducción floral (forza) a los 9–10 meses.'),
            ('COSECHA', 420, 480, None, 'Cosecha 5–6 meses después de la inducción.'),
        ],
    },
    {
        'nombre': 'Plátano', 'tipo': 'FRUTA', 'region': 'Caribe (Talamanca)',
        'unidad': 'Unidad', 'perenne': True, 'cenada_producto': 'platano-primera-verde-y-maduro',
        'meses_siembra': [5, 6, 7], 'meses_cosecha': TODO_EL_ANO,
        'altitud': '0–800 msnm',
        'descripcion': 'Primera cosecha a los 11–14 meses; después produce de forma continua.',
        'riego': 'Generalmente sin riego en el Caribe. En zonas con época seca marcada, riegue en esos meses.',
        'fertilizacion': 'Cada 2–3 meses, con énfasis en potasio y nitrógeno.',
        'plagas': 'Sigatoka negra: deshoja sanitaria cada 1–2 semanas y fungicidas. Picudo negro: trampas de '
                  'pseudotallo. Nematodos: use semilla limpia. ' + SFE,
        'zonas': [
            ('HUETAR_CARIBE', 'Talamanca, Matina, Siquirres', 'PRINCIPAL'),
            ('HUETAR_NORTE', 'Sarapiquí, San Carlos', 'SECUNDARIA'),
            ('BRUNCA', 'Zona Sur', 'SECUNDARIA'),
        ],
        'labores': [
            ('SIEMBRA', [5, 6, 7], 'Siembra de cormos (semilla) limpios al inicio de las lluvias.'),
            ('FERTILIZACION', [5, 7, 9, 11], 'Fertilización cada 2–3 meses.'),
            ('FUMIGACION', TODO_EL_ANO, 'Deshoja sanitaria y control de Sigatoka negra; trampas para picudo.'),
            ('OTRA', TODO_EL_ANO, 'Deshija (madre, hijo, nieto), embolse y apuntalado de racimos.'),
            ('COSECHA', TODO_EL_ANO, 'Cosecha continua una vez en producción.'),
        ],
    },
    {
        'nombre': 'Repollo', 'cenada_producto': 'repollo-verde', 'tipo': 'VERDURA', 'region': 'Cartago',
        'unidad': 'kg', 'meses_siembra': TODO_EL_ANO, 'meses_cosecha': TODO_EL_ANO,
        'dias_a_cosecha': 90, 'altitud': '1200–3000 msnm',
        'rendimiento_ha': 40000,
        'riego': 'Cada 3 días en época seca; la falta de agua en formación de cabeza reduce el tamaño.',
        'fertilizacion': 'Fertilización de fondo y nitrógeno entre los 20 y 40 días.',
        'plagas': 'Palomilla dorso de diamante: rote insecticidas para evitar resistencia. Pudrición negra '
                  '(bacteria) con lluvia. Hernia de la col en suelos ácidos: encale según análisis. ' + SFE,
        'zonas': [
            ('CENTRAL_ORIENTAL', 'Cartago: Pacayas, Tierra Blanca, Llano Grande', 'PRINCIPAL'),
            ('CENTRAL_OCCIDENTAL', 'Zarcero', 'SECUNDARIA'),
        ],
        'labores': [
            ('PREPARACION', -30, -1, None, 'Almácigo en bandejas (unos 30 días).'),
            ('SIEMBRA', 0, None, None, 'Trasplante.'),
            ('FERTILIZACION', 0, None, None, 'Fertilización de fondo.'),
            ('RIEGO', 0, 85, 3, 'Riego regular.'),
            ('FUMIGACION', 7, 85, 7, 'Revise palomilla cada semana.'),
            ('MALEZAS', 15, 45, 15, 'Control de malezas.'),
            ('FERTILIZACION', 20, 40, 20, 'Nitrógeno.'),
            ('COSECHA', 85, 100, None, 'Cosecha con la cabeza firme.'),
        ],
    },
    {
        'nombre': 'Lechuga', 'tipo': 'VERDURA', 'region': 'Cartago, Zarcero',
        'unidad': 'Unidad', 'cenada_producto': 'lechuga-americana', 'meses_siembra': TODO_EL_ANO, 'meses_cosecha': TODO_EL_ANO,
        'dias_a_cosecha': 60, 'altitud': '1200–3000 msnm',
        'rendimiento_ha': 50000,  # cabezas por hectárea
        'riego': 'Riegos ligeros y frecuentes (cada 2 días en época seca); evite mojar el follaje al atardecer.',
        'fertilizacion': 'Fertilización de fondo y nitrógeno a los 15–25 días.',
        'plagas': 'Áfidos y babosas; Sclerotinia y mildiu (Bremia) con lluvia. ' + SFE,
        'zonas': [
            ('CENTRAL_ORIENTAL', 'Cartago: Pacayas, Llano Grande', 'PRINCIPAL'),
            ('CENTRAL_OCCIDENTAL', 'Zarcero', 'PRINCIPAL'),
        ],
        'labores': [
            ('PREPARACION', -25, -1, None, 'Almácigo en bandejas (unos 25 días).'),
            ('SIEMBRA', 0, None, None, 'Trasplante.'),
            ('FERTILIZACION', 0, None, None, 'Fertilización de fondo.'),
            ('RIEGO', 0, 55, 2, 'Riego ligero y frecuente.'),
            ('FUMIGACION', 7, 55, 7, 'Revise áfidos, babosas y manchas.'),
            ('FERTILIZACION', 15, 25, None, 'Nitrógeno.'),
            ('COSECHA', 55, 70, None, 'Cosecha con la cabeza formada.'),
        ],
    },
    {
        'nombre': 'Mango', 'tipo': 'FRUTA', 'region': 'Orotina, Pacífico Central',
        'unidad': 'kg', 'perenne': True,
        'meses_siembra': [5, 6], 'meses_cosecha': [3, 4, 5, 6],
        'altitud': '0–600 msnm',
        'riego': 'Evite regar antes de la floración: el estrés de la época seca la induce. Riego ligero en el cuaje si hace falta.',
        'fertilizacion': 'Después de la cosecha y a mitad de la época lluviosa.',
        'plagas': 'Antracnosis en floración y fruto pequeño (diciembre–marzo); mosca de la fruta en maduración: '
                  'trampas y recolección de fruta caída. ' + SFE,
        'zonas': [
            ('PACIFICO_CENTRAL', 'Orotina, San Mateo, Esparza', 'PRINCIPAL'),
            ('CHOROTEGA', 'Guanacaste', 'SECUNDARIA'),
        ],
        'labores': [
            ('SIEMBRA', [5, 6], 'Plantación al inicio de las lluvias.'),
            ('OTRA', [6, 7], 'Poda después de la cosecha.'),
            ('FERTILIZACION', [6, 9], 'Fertilización.'),
            ('FUMIGACION', [12, 1, 2, 3], 'Antracnosis en floración; trampas de mosca de la fruta.'),
            ('RIEGO', [2, 3], 'Riego ligero en el cuaje si hace falta.'),
            ('COSECHA', [3, 4, 5, 6], 'Cosecha.'),
        ],
    },
]

PROVEEDORES = [
    {
        'nombre': 'INTA – Instituto Nacional de Innovación y Transferencia en Tecnología Agropecuaria',
        'sitio_web': 'https://www.inta.go.cr', 'semillas': True, 'analisis_suelo': True, 'asistencia_tecnica': True,
        'notas': 'Laboratorio de suelos y análisis foliares; variedades mejoradas. Consulte servicios y tarifas en su sitio.',
    },
    {
        'nombre': 'Centro de Investigaciones Agronómicas (CIA) – Universidad de Costa Rica',
        'sitio_web': 'https://www.cia.ucr.ac.cr', 'analisis_suelo': True,
        'notas': 'Análisis de suelos, foliares, aguas y abonos orgánicos, con recomendaciones de fertilización.',
    },
    {
        'nombre': 'Oficina Nacional de Semillas (ONS)',
        'sitio_web': 'https://www.ofinase.go.cr', 'semillas': True,
        'notas': 'Certificación de semillas y registro de comercializadores: consulte quién vende semilla certificada.',
    },
    {
        'nombre': 'Servicio Fitosanitario del Estado (SFE)',
        'sitio_web': 'https://www.sfe.go.cr', 'agroquimicos': True,
        'notas': 'Consulte si un agroquímico está registrado y autorizado para su cultivo. Reporte plagas de vigilancia como el HLB de los cítricos.',
    },
    {
        'nombre': 'MAG – Agencias de Extensión Agropecuaria',
        'sitio_web': 'https://www.mag.go.cr', 'asistencia_tecnica': True,
        'notas': 'Hay una agencia de extensión en cada zona agrícola: asistencia técnica y orientación sobre fechas y prácticas.',
    },
    {
        'nombre': 'PIMA – Programa Integral de Mercadeo Agropecuario (CENADA)',
        'sitio_web': 'https://www.pima.go.cr', 'informacion_mercado': True,
        'notas': 'Publica los precios mayoristas del CENADA. Puede importarlos en la sección Precios para calcular el índice estacional.',
    },
    {
        'nombre': 'CNP – Consejo Nacional de Producción',
        'sitio_web': 'https://www.cnp.go.cr', 'informacion_mercado': True,
        'notas': 'Información de mercados y Programa de Abastecimiento Institucional (PAI).',
    },
]
for _p in PROVEEDORES:
    _p['es_institucion'] = True
