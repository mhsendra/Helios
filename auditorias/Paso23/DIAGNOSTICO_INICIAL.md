# Diagnóstico inicial — Paso 23
Fecha de inspección: 2026-12-17 15:22 (Europe/Madrid)

## Alcance e inventario

Se inspeccionó en solo lectura el contenido de Paso 22 en ../Paso22. Hay 125 archivos fuera de las carpetas de respaldo y caché; incluye los nueve contratos JSON Schema, siete módulos funcionales más el paquete CLI, 17 pruebas reportadas, 20 escenas/anotaciones, 20 fuentes PNG, 20 máscaras y documentación/informes. Se preservarán en origen; Paso 23 trabajará sobre copia independiente.

## Estado de contratos

Los nueve esquemas declaran Draft 2020-12 y cubren los nueve nombres de entidad esperados. No contienen propiedades $ref ni resolución entre esquemas. La escena acepta arrays de objetos genéricos; la geometría se modela con comprobaciones superficiales, sin estructuras completas para anillos/coordenadas. La forma de JSON no valida referencias cruzadas.

## Estado de validación JSON

validator/schema_validator.py usa un comprobador manual parcial (type, required, enum, const, bounds y pattern); no implementa Draft 2020-12, formato date/date-time, composición, referencias ni metavalidación check_schema. validate_schema_directory solo parsea JSON y mira el URI de draft. El validador de dataset aplica schema a Scene y luego una versión manual simplificada a entidades anidadas. La CLI devuelve diagnósticos como strings.

## Estado geométrico y rasterización

geometry_validator.py recorre coordenadas manualmente y detecta algunos anillos abiertos, valores no finitos, límites, área cero, cruces estrictos y agujeros fuera. No cubre la topología completa de GEOS: contactos colineales, anillos inválidos complejos, solapes de multipolígonos ni relaciones de cobertura. Rasterizer usa la prueba punto-en-polígono en centros de píxel, pero no valida geometría antes de rasterizar ni define rigurosamente los casos de límite. No hay propuestas de reparación independientes.

## Cobertura reportada y dependencias

Paso 22 reporta 17 pruebas aprobadas. Las pruebas revisadas cubren parte de schemas, geometría, referencias, estados, rasterización y hashes, pero no check_schema, $ref, topología Shapely/GEOS, CLI exhaustiva ni propuesta de reparación. En el Python activo (3.14.6) hay pytest 9.2.0, Pillow 12.1.0 y NumPy 2.3.5. jsonschema y shapely no están instalados; pip cache no tiene ruedas locales. Hay aproximadamente 5.69 GB libres en C:. Se investigará instalación aislada en el destino Paso 23; si la red o compatibilidad lo impiden, el resultado se marcará BLOQUEADO/PARCIAL, sin simular el motor requerido.

## Compatibilidad y decisiones conservadas

Se conservarán los nueve IDs de esquema, versión de contrato 1.0.0, los estados y las etiquetas visuales, pixel_edge_xy_v1, su semántica de RoofRegion/RoofFacet, las escenas negativas, la distinción entre visual y físico y las 20 escenas previas. Ninguna máscara se tratará como verdad de referencia. Se respetarán los elementos auxiliares que solapan cubierta y no se inferirá geometría física.

## Plan de modificación propuesto

1. Crear copia de trabajo aislada de código, esquemas, pruebas y dataset Paso 22, sin alterar el origen.
2. Preparar entorno local y comprobar versiones reales de jsonschema, referencing y Shapely/GEOS.
3. Rehacer schemas con Draft202012Validator, check_schema, FormatChecker y referencias $ref registradas offline.
4. Separar errores JSON Schema de diagnósticos semánticos estructurados.
5. Sustituir comprobaciones topológicas manuales por Shapely/GEOS; reportar invalidez y ofrecer reparación propuesta independiente, nunca mutación automática.
6. Especificar rasterización de centros de píxel y validar entrada/rangos antes de exportar.
7. Añadir fixtures válidos e inválidos y pruebas unitarias, integración CLI y regresión de las 20 escenas originales.
8. Ejecutar validación reproducible, documentar versiones, conservar transcripción y generar/verificar manifiesto SHA-256.

No se ha modificado el repositorio original ni Paso 22.
