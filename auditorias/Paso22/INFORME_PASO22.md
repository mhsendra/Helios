# Informe Paso 22 — PARCIAL

## Objetivo

Crear contratos versionados, validación independiente, ejemplos sintéticos y pruebas sin modificar el repositorio original ni reutilizar datos reales.

## Arquitectura

Se entregan nueve JSON Schema con Draft 2020-12 declarado, módulos de validación de registros, geometría, referencias, estados y dataset, rasterizador PNG y CLI. El dataset tiene 20 escenas generadas con Pillow, JSON de fuente y escena, vectores y 20 máscaras derivadas. Se conserva el historial de construcción en backups/; no es parte del manifiesto de entregables.

## Resultados

- Esquemas: 9 archivos, todos parseables y comprobados con las restricciones implementadas.
- Dataset: 20 escenas, 20 imágenes y 20 máscaras.
- Pytest: 17 pasaron, 0 fallaron.
- Validación completa del dataset: PASS, 20 escenas, 0 errores y 0 advertencias.
- Rasterización: determinista; 20 hashes repetidos idénticos.
- Validación repetida: resultados idénticos.
- Auditoría: fuentes, anotaciones y máscaras no cambiaron durante la comprobación.
- Entorno: Python 3.14.6, pytest 9.2.0, Pillow 12.1.0, NumPy 2.3.5.
- Informes: reports/validation.json, reports/validation.md, reports/pytest.xml, reports/reproducibility.json y transcripción.

## Decisiones adoptadas

Coordenadas pixel_edge_xy_v1: origen superior izquierdo, ejes X/Y a derecha/abajo, dominio cerrado por bordes [0,width] × [0,height] y centros (i+0.5,j+0.5). PNG L binario usa 0 fuera y 255 dentro, muestreo en centros, sin antialias y agujeros excluidos. Las anotaciones son visuales; la geometría física requiere evidencia independiente. Incertidumbre explícita, escenas negativas con autoría de inspección y referencias N:M.

No se usaron fotografías reales, fuentes externas, anotaciones R29 ni datos catastrales. Las fechas y georreferenciación sintéticas se declaran como desconocidas/no georreferenciadas.

## Dependencias

Pillow y NumPy generan imágenes y máscaras; pytest ejecuta las pruebas. Las versiones efectivamente usadas constan en reports/reproducibility.json.

## Limitaciones

El entorno no tenía jsonschema ni shapely, y no se descargaron. Por ello, validator/schema_validator.py comprueba un subconjunto de keywords (tipos, requeridos, enum, const, límites y patrón), no toda la semántica del metamodelo Draft 2020-12. El validador geométrico propio detecta varias condiciones de anillo, límites, área y cruces estrictos, pero no sustituye un motor topológico robusto ni resuelve todos los casos de contacto, solape entre polígonos, multipolígonos inválidos o bordes compartidos complejos. Los esquemas Scene permiten objetos anidados genéricos y el validador Python completa parte de esa validación. La cobertura de estados es un primer contrato, no una política adjudicativa exhaustiva.

Los casos sintéticos comprueban formato y flujo, no precisión sobre cubiertas reales ni preparación para entrenamiento.

## Decisiones pendientes

Antes de datos reales se debe adoptar un validador completo Draft 2020-12 y GEOS/Shapely, formalizar completamente las entidades anidadas y reglas de solape, y revisar el contrato con especialistas de anotación.

## Recomendación para el Paso 23

Revisión de los contratos y decisiones pendientes. Luego, diseñar una interfaz de anotación que emita este formato y sus eventos sin elevar etiquetas provisionales a verdad de referencia. No iniciar entrenamiento basándose en el dataset sintético.
