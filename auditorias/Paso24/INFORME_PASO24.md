# Informe Paso 24 — Auditoría independiente

**Dictamen: NO ACEPTADO para iniciar un piloto real con el flujo actual.** La base de contratos sirve para prototipos visuales 2D con datos sintéticos, pero se demostraron falsos negativos de trazabilidad y coherencia que pueden aceptar datos reales contradictorios.

## Resumen ejecutivo

Se inspeccionaron los diez esquemas y módulos de validación de Paso 23, se ejecutaron 12 pruebas independientes sobre una copia/lectura de los artefactos, y se compararon las 20 máscaras mediante un rasterizador de referencia JavaScript independiente y decodificación PNG independiente. Las máscaras coincidieron píxel por píxel. Los 68 `$ref` se resolvieron y los diez documentos pasan la metavalidación Draft 2020-12.

Se reprodujeron cinco defectos importantes: los eventos no se ordenan ni enlazan con continuidad cronológica; dos archivos `SourceImage` pueden compartir ID y el dataset aún pasa; los paths de cada caso del manifiesto no se verifican; una adjudicación acepta dos veces la misma versión; y se permite que el `RoofRegion` use una fuente distinta a las fuentes del edificio asociado. La API aislada de referencias también trata el `source_id` del propio documento como catálogo cuando no se entrega catálogo.

## Evidencias resumidas

- Esquemas: 10 documentos (nueve entidades más `common.schema.json`), Draft 2020-12 PASS; 68 referencias resolubles, ninguna rota. El décimo archivo es el común: reúne `$defs` compartidos y está correctamente cargado en el registry offline.
- Dataset: 20 escenas y 26 adversariales; 8 esperados válidos, 18 inválidos y una advertencia prevista. No hay duplicados byte a byte entre fixtures.
- Raster: 20/20 máscaras coinciden con la referencia independiente; cero píxeles distintos, errores de orientación o inversión detectados en estas máscaras.
- Integridad: Paso 23: 4.156 entradas, cero faltantes o discrepancias y cero adicionales no manifestados. 3.926 son archivos de `.venv` y 5 de `.pytest_cache`; el resto incluye documentación, código, reportes, esquemas, dataset, pruebas y bytecode. Paso 22: 124 entradas coinciden; sus 109 archivos adicionales pertenecen exclusivamente a `backups`, `.pytest_cache` y `__pycache__`, exclusiones declaradas por su generador.
- Ejecución independiente: 12 pruebas aprobadas. Se validaron falsos negativos de forma intencional; sus nombres y reproducciones están en `independent_test_suite.py`, `independent_dataset_probes.py` e `independent_semantic_probes.py`.
- Repo original: HEAD `e92d868de13c64185f6458347260f7753571d51e`, rama `feature/roof-mapping`, `git diff` y `git diff --cached` vacíos. `git status` enumeró archivos no rastreados preexistentes y emitió advertencias de acceso denegado en carpetas no rastreadas; por eso la enumeración completa de untracked no se considera independiente ni limpia.

## Defectos importantes

1. **P24-001, alta:** la secuencia de estado se deriva del orden de la lista, no de `timestamp_utc`; los enlaces `previous_version_id` tampoco se cotejan con orden temporal ni continuidad de estados. Una revisión fechada después puede preceder en el array a un evento anterior y el estado actual se acepta como provisional. Reproducción en `independent_test_suite.py::test_event_history_uses_array_order_not_timestamp`.
2. **P24-002, alta:** IDs `source_id` duplicados entre archivos se sobrescriben en `source_records[sid]`. Una copia de prueba con dos fuentes `src_01` valida el dataset completo con status PASS. Reproducción: `independent_dataset_probes.py::test_duplicate_source_ids_are_not_reported`.
3. **P24-003, alta:** el esquema permite `annotation_file` e `image_file` en cada `manifest_case`, pero el validador nunca los abre ni compara con los archivos del dataset. Un manifiesto con ambos paths apuntando a `../../outside/...` continúa en PASS. Reproducción: `independent_dataset_probes.py::test_manifest_case_file_paths_are_not_checked`.
4. **P24-004, media:** `ADJUDICATED` solo requiere una lista de longitud ≥2; no exige versiones distintas ni un historial previo que alcance `REVIEWED`. Una adjudicación comparando `v1` con `v1` pasa `validate_references`. Reproducción: `independent_semantic_probes.py::test_adjudication_accepts_same_version_twice`.
5. **P24-005, media:** se verifica que Building y RoofRegion mencionen fuentes existentes, pero no que la fuente del techo pertenezca a `Building.source_ids`. La combinación `Building(src2) → RoofRegion(src1)` pasa referencias. Reproducción: `independent_semantic_probes.py::test_roof_source_need_not_be_one_of_building_sources`.
6. **P24-006, media:** al llamar `validate_references(scene)` sin `source_ids`, la línea de fallback crea el catálogo a partir del mismo `scene.source_id`; un ID inexistente no produce error. El validador del dataset entrega un catálogo explícito, así que el falso negativo afecta sobre todo usos directos de la API. Reproducción: `independent_test_suite.py::test_reference_api_without_catalog_accepts_unknown_source`.

Detalle, ubicaciones y recomendaciones: `DEFECTOS_ENCONTRADOS.csv` y los informes especializados.

## Decisión sobre el siguiente paso

- **Herramienta asistida:** puede iniciarse un prototipo que solo consuma/produzca fixtures sintéticos y guarde anotaciones como borradores. No se debe presentar como validado ni usar sus resultados para decisiones reales.
- **Piloto de 30–50 edificios:** no con la validación actual. Antes deben corregirse P24-001 a P24-005 y repetirse las pruebas independientes de historial, unicidad, enlaces y manifiestos. Después, iniciar un piloto controlado, visual 2D, con revisión humana doble, procedencia/licencia documentada, copia inmutable de fuente y exportación etiquetada como provisional.
- **Entrenamiento:** no recomendado. Antes hacen falta etiquetas revisadas y adjudicadas, reglas de aceptación, auditoría de desacuerdo y particiones geográficas independientes; las 20 escenas sintéticas no acreditan precisión real.
- **Reconstrucción física:** no está preparada. Se requieren imágenes calibradas/georreferenciadas, escala y CRS, evidencia de elevación como LiDAR/DSM/estéreo o levantamientos, control de campo y validación física independiente.

## Limitaciones

No fue posible evaluar exactitud con edificios reales porque el dataset Paso 23 es sintético. El chequeo geométrico prueba reglas implementadas en píxeles 2D, no semántica física. La prueba raster de referencia es independiente del algoritmo de Paso 23, pero utiliza los mismos vectores declarados; no demuestra que esas etiquetas sean correctas. El hash acredita igualdad de bytes respecto de los manifiestos, no autenticidad de los datos ni corrección del software.

El detalle está en `AUDITORIA_ESQUEMAS.md`, `AUDITORIA_SEMANTICA.md`, `AUDITORIA_GEOMETRICA.md`, `AUDITORIA_RASTERIZACION.md`, `AUDITORIA_PRUEBAS.md`, `AUDITORIA_DATASET.md`, `AUDITORIA_INTEGRIDAD.md` y `PREPARACION_DATOS_REALES.md`.
