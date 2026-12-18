# Contratos JSON Schema

## Versionado e IDs

Se conservan los nueve contratos de dominio y schema_version 1.0.0. Cada esquema declara Draft 2020-12 y un $id estable bajo https://helios.invalid/schemas/. Se añadió common.schema.json para definiciones reutilizables; por ello la metavalidación informa diez documentos: nueve entidades y uno de tipos comunes.

## Referencias

Los esquemas usan $ref relativo a los IDs estables para que Scene valide entidades anidadas contra sus contratos reales. El registro referencing carga todos los recursos desde disco; no se consulta la red. Cada referencia se resuelve explícitamente y una referencia inexistente genera ref_unresolved.

## Restricciones

- SourceImage: dimensiones positivas, hash SHA-256, fecha con format=date, espacio de coordenadas fijo, estados explícitos y metadatos de georreferenciación anulables.
- Building: source_ids no vacío y único; asociación con cubierta N:M permanece permitida.
- RoofRegion: geometría Polygon/MultiPolygon, clase visual, visibilidad, estado, revisión, eventos y límites compartidos tipados.
- RoofFacet: geometría visual candidata sin pendiente/elevación físicas.
- RoofElement: clases de obstáculo; su relación espacial la decide la capa semántica/topológica.
- UncertaintyRegion: causa explícita y cubierta opcional.
- Scene: arrays anidados referenciados a los esquemas entidad; una escena negativa requiere inspección/autoria y condiciones coherentes con su estado.
- AnnotationEvent: timestamp_utc con format=date-time, entidad, actor/autor, versiones, motivo, campos de transición, revisor/adjudicador y evidencia consultada.
- DatasetManifest: fecha, escenas/casos con estructura comprobada y limitaciones.

Las posiciones GeoJSON son pares numéricos 2D; anillos, polígonos y multipolígonos tienen sus niveles de anidación restringidos. El JSON Schema valida forma y tipos; las referencias entre IDs y relaciones espaciales se validan en una capa distinta.

## Validación

SchemaCatalog usa Draft202012Validator, check_schema por archivo y FormatChecker. Los errores JSON Schema incluyen layer, severity, code/keyword, message, file, instance_path, schema_path y details. Errores de parseo se reportan como json_document/json_parse. No se resuelven $ref mediante accesos HTTP.
