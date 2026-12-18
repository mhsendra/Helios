# Auditoría de pruebas

No se tomó la repetición de la suite de Paso 23 como evidencia suficiente. Se revisó su fuente: la prueba adversarial compara códigos esperados por fixture y exige que casos marcados válidos no tengan errores; hay checks explícitos de formatos, refs rotas, paths, estados, warnings, máscaras, e integridad. Algunas aserciones usan como expectativa las listas escritas junto al mismo fixture, y no existe corpus real con referencia independiente. Las pruebas de raster guardan píxeles concretos para límites/agujeros/MultiPolygon, además de hashes repetidos. Los errores también se prueban.

Paso 24 añadió 12 pruebas independientes en tres scripts: ocho de metavalidación/referencias/estados/topología, dos de copia aislada de dataset y dos de semántica. **12 aprobadas.** Cuatro prueban deliberadamente falsos negativos confirmados, por lo que “aprobada” significa que reproducen la conducta cuestionada, no que la conducta sea correcta. La rasterización se contrastó además en 20 máscaras con una implementación de referencia distinta.

Cobertura adversarial Paso 23: 26 casos, 8 válidos y 18 inválidos; una advertencia revisable está cubierta. Hay self-intersection, anillo abierto/degenerado, agujero exterior, multipolígono, solape/hueco/contacto, incertidumbre, exterior de imagen, escena negativa, referencias y estado. No hay fixtures para IDs duplicados de SourceImage, paths rotos de `manifest_case`, timestamps fuera de orden, adjudicación de la misma versión dos veces, fuente incompatible Building/RoofRegion ni transformación de imagen a terreno malformada. Esos huecos fueron atacados por las pruebas Paso 24.

Las pruebas corren como suites separadas y utilizan copias bajo Paso 24 para alterar datos; Paso 22/23 se leen sin bytecode/caché. La regresión original Paso 23 indica 30 pasadas en sus reportes, pero esta auditoría no usa ese número como dictamen; el foco son las nuevas reproducciones y la comparación independiente.

Resultados: `independent_tests.txt`, `independent_dataset_probes.txt`, `independent_semantic_probes.txt`, `independent_results.json`.
