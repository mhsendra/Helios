# Limitaciones

- Solo coordenadas de imagen 2D; no CRS terreno, LiDAR, altura, pendiente física ni precisión geográfica.
- Shapely/GEOS valida las relaciones implementadas; tolerancias de área 1e-8 píxel² y línea 1e-7 píxel son parámetros explícitos.
- Un elemento que sobresale produce advertencia, no error, porque el contrato permite solape auxiliar; requiere revisión humana.
- RoofFacet debe cubrir el RoofRegion salvo incertidumbre declarada; no se modela una confianza probabilística de la franja faltante.
- make_valid puede cambiar Polygon por MultiPolygon o GeometryCollection. Solo se entrega una propuesta y requiere aceptación humana.
- Los 20 casos de regresión y los 26 adversariales son sintéticos; no acreditan precisión real ni entrenamiento.
- Los $id usan el dominio reservado helios.invalid y un registry local; publicar contratos requerirá decidir URIs de producción.
- El historial de versiones se valida dentro de cada Scene, el ámbito conservado por el formato actual.
