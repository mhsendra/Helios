# Preparación para datos reales

## Preparación para anotación asistida

El esquema puede guardar imagen original por nombre/hash/dimensiones, fecha/proveedor/licencia, georreferenciación como estado y metadatos de CRS/resolución; edificios, región visual de cubierta, faldones visuales candidatos, elementos y regiones de incertidumbre; anotador, revisor, estados, eventos y algunas banderas de evidencia. Sirve de punto inicial para un prototipo de interfaz, usando fixtures sintéticos y guardando salidas como borrador.

Los contratos no modelan evidencia como objeto durable (identificador, hash, URI y fecha de cada fuente consultada); `evidence_viewed` solo marca booleanos. `RoofRegion.source_id` puede no corresponder al `Building.source_ids`. El historial temporal y la unicidad de SourceImage fallan como se demuestra. No se debe usar el estado validado como aceptación de verdad terreno hasta remediar estos puntos.

Oclusión y sombras tienen razones explícitas; vegetación cae en `other` y no se distingue de otras causas. Elementos auxiliares cubren chimeneas, lucernarios, buhardillas, HVAC, antenas y paneles. `RoofFacet.visual_class` es explícitamente visual (`apparent_slope`, `flat_surface`, `uncertain_surface`), pero `roof_type` contiene `pitched_roof` y puede confundirse con una propiedad física: en este piloto debe tratarse como apariencia interpretada, no como pendiente medida.

## Piloto

No iniciar todavía el piloto de 30–50 edificios con la cadena de validación actual. Tras corregir P24-001…005 y una segunda aceptación, el piloto puede restringirse a polígonos visuales 2D, fuente inmutable con procedencia/licencia, 2 anotadores/revisor, estados DRAFT/PROVISIONAL claramente diferenciados, adjudicación auditable y muestreo estratificado por oclusión, sombra, vegetación, tipo de cubierta y resolución. Mantener acceso a la imagen fuente y evidencia original, no solo el PNG de salida.

## Entrenamiento

No entrenar todavía. Exigir acuerdo de anotadores, revisión de bordes y topología, adjudicaciones y criterios de inclusión/exclusión. Separar train/validation/test por área geográfica y edificio, sin escenas vecinas o recortes del mismo techo a ambos lados. El dataset sintético solo verifica formato y ejecución.

Métricas posibles en piloto tras control: IoU/Dice de región contra adjudicación, precisión/recall por clase de elemento, distancia de contorno, tasa de discrepancia entre anotadores, tasa de incertidumbre/adjudicación, aceptación/rechazo por revisor, tiempo de anotación y error por estrato. No medir aún exactitud absoluta de techo real sin referencia confiable; no informar accuracy de pendiente, orientación, altura, área geográfica ni geometría física.

## Reconstrucción física

Hace falta información métrica: ortofoto con CRS, tamaño de píxel, geotransformación y precisión; elevación DSM/DTM o nube LiDAR/estéreo, altura de alero/cumbrera, control topográfico o mediciones de campo; fechas sincronizadas y método de adquisición; etiquetas físicas con evidencia independiente y tolerancias. Validar pendiente/orientación en grados y geometría 3D contra levantamientos. Las coordenadas de pixel_edge_xy_v1 solo describen apariencia proyectada.
