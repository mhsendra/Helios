# Auditoría de esquemas

**Resultado:** Draft 2020-12 PASS; uso real para el piloto condicionado por validaciones semánticas.

Se inspeccionaron diez JSON (`schemas/*.schema.json`). Todos declaran el URI oficial de Draft 2020-12 y `$id` único bajo `https://helios.invalid/schemas/`. La ejecución independiente de `Draft202012Validator.check_schema` no halló errores. El walker recursivo encontró 68 referencias, todas resolubles en el catálogo local (incluidas las referencias `#/$defs` de `common.schema.json`). El `SchemaCatalog` monta `$id` en `referencing.Registry` y activa `FormatChecker`; los formatos que más afectan son fecha y fecha-hora. No se detectaron ciclos entre recursos de entidad; hay referencias locales a definiciones comunes.

El décimo esquema es `common.schema.json`, añadido respecto a los nueve contratos de Paso 22. Contiene `$defs` de ID, coordenadas, polígonos, límites, inspección, estado de revisión y caso de manifiesto. Está integrado en la carga del catálogo y los `$ref` se resuelven sin red.

La relación de estructuras está anidada como `Scene → Building/RoofRegion/RoofFacet/...`; una `RoofRegion` enlaza `building_ids` y `source_id`, y `RoofFacet` enlaza `roof_id`. JSON Schema no puede garantizar referencias existentes, unicidad global, compatibilidad de fuente ni validez topológica; eso queda a la capa semántica. Caso real formalmente válido pero contradictorio: fixture `missing_building_reference.json` pasa el esquema de Scene y falla luego `building_reference_missing`.

Los contratos imponen `additionalProperties:false` en entidades y `schema_version == 1.0.0`. Esto evita extensiones silenciosas, pero requiere versionar el esquema para cualquier campo nuevo y no es una política de compatibilidad futura. `metadata` de RoofRegion es objeto abierto; Building.footprint_reference e SourceImage.metadata.image_to_ground aceptan objetos poco tipados. El anillo tiene `minItems:4`, pero el cierre no puede expresarse con estas restricciones simples: un anillo abierto pasa el contrato JSON Schema, aunque la capa geométrica lo rechaza. Por tanto, validar solo el schema no basta.

El modelo representa estados DRAFT/INCOMPLETE, clase uncertain, razón de incertidumbre y casos negativos inspeccionados. Es posible registrar procedencia/licencia/fecha, resolución, CRS y una transformación de imagen a terreno genérica; no hay contrato tipado para la matriz ni unidades, ni vínculo formal con un archivo de evidencia verificable. `annotation_file`/`image_file` de los casos son strings no vacíos, no rutas resueltas.

**Aceptación de esquemas:** metamodelo, IDs y refs correctos. No aceptar un documento como coherente usando únicamente SchemaCatalog; debe pasar también controles semánticos y geométricos, y quedan defectos de esos controles registrados en P24-001…006.
