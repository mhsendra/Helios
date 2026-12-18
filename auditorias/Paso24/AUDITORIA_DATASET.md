# Auditoría del dataset sintético

Inventario verificado: 20 anotaciones originales y 20 fuentes; 26 fixtures adversariales con 8 `valid`, 18 `invalid` y una advertencia `element_partial`. Sus `case_id` son únicos y no hay contenido JSON byte a byte duplicado. El dataset cubre polígonos, agujeros, MultiPolygon, límites compartidos, componentes conectados/no conectados, casos negativos, referencias rotas, estado, elementos e incertidumbre explícita.

La relación vector-raster se comprobó independientemente en las 20 máscaras: coincidencia exacta. La manifestación Paso 23 describe los 20 archivos de anotación y las fuentes esperadas. Las 20 escenas son sintéticas y no sirven para métricas de precisión en cubiertas reales.

Huecos de cobertura relevantes, comprobados en copia: no hay IDs de fuente duplicados; la validación los acepta con `status=PASS` después de que el catálogo sobrescribe el ID. Paths inexistentes/exteriores en `manifest_case` también pasan. La lista adversarial no comprueba orden temporal ni duplicación de versiones en adjudicación; Paso 24 reprodujo ambas. Los casos válidos/ inválidos son casos de control del validador, no etiquetas de verdad terreno real.

Recomendación: conservar los casos sintéticos como smoke/regresión, y añadir negativos de integridad global y estado antes de usar anotaciones reales.
