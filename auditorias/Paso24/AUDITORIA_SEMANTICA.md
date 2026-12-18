# Auditoría semántica y de referencias

La capa distingue errores de schema, semántica, geometría e integridad en `dataset_validator.py`; el ejemplo de referencia a Building inexistente es formalmente válido bajo el esquema y el validador combinado lo rechaza. Las ubicaciones de JSON Schema incluyen `instance_path` y `schema_path`. En cambio, varios diagnósticos de `validate_references` no incluyen archivo ni JSON Pointer, por lo que encontrar una relación rota con IDs repetidos o colecciones largas exige búsqueda adicional.

Pruebas reproducibles independientes confirmaron:

- **Orden de evento:** una cadena `v1 → v2` con timestamp más reciente en v2, pero lista `[v2,v1]`, es aceptada si el estado actual coincide con el último elemento del array. No se valida timestamp monotónico ni correspondencia de `from_status` con el evento predecesor. P24-001, alta.
- **ID de fuente duplicado:** dos SourceImage con el mismo `source_id` quedan en un diccionario y la segunda entrada sobrescribe a la primera sin error. Un dataset de copia con duplicidad pasa completo. P24-002, alta.
- **Adjudicación:** dos IDs de versión iguales satisfacen `len(compared_version_ids) >= 2`; tampoco se exige que el historial anterior incluya una transición revisada antes de adjudicar. P24-004, media.
- **Compatibilidad de fuente:** RoofRegion y Building pueden señalar fuentes diferentes, siempre que ambas existan. P24-005, media.
- **Catálogo opcional:** omitir `source_ids` hace que el propio ID de Scene sea el catálogo permitido, ocultando referencias inexistentes. La ruta de `validate_dataset` pasa el catálogo global, pero la API directa no. P24-006, media.
- **Manifiesto:** `scene_files` se compara con archivos de anotación y `cases` compara `scene_id/source_id`; los paths `annotation_file` e `image_file` declarados no se validan. La copia de prueba sigue en PASS con paths externos inexistentes. P24-003, alta.

Las pruebas de estado sí detectan revisor igual a autor, transición prohibida, versiones ausentes/duplicadas/cíclicas y mismatch de entidad adjudicada. Sin embargo, la versión duplicada dentro de la lista de comparación no se considera repetición; timestamps y continuidad de estado no se comprueban. Las escenas negativas sí exigen inspección, y `NO_TARGET_VISIBLE` no permite edificios/techos; la ausencia de anotación se separa de una escena negativa mediante `scene_status`.

Los eventos fuera de orden, la fuente sobrescrita y el manifiesto sin paths reales son riesgos para trazabilidad, procedencia y reconstrucción del estado aceptado. Requieren corrección antes de un piloto con datos reales.
