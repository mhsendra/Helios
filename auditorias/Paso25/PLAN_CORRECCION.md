# Paso 25 — corrección de integridad y trazabilidad

## Base de trabajo

- Rama: `work/paso25-integridad-trazabilidad`
- Evidencia base: Paso22, Paso23 y Paso24 en esta misma rama.
- Paso22, Paso23 y Paso24 se consideran evidencia histórica y permanecen inalterados.
- Implementación nueva: `auditorias/Paso25/`.
- Dataset de validación: exclusivamente el dataset sintético Paso23.
- No se permite R29, catastro, datos reales, entrenamiento ni integración en Helios.

## Defectos confirmados en Paso24

1. **Cronología de eventos:** la cadena se valida según relaciones de versión, pero no se comprueba que la marca temporal de cada evento sea posterior a la de su predecesor. La comprobación del estado actual usa el orden del array y no el orden temporal.
2. **IDs de fuente duplicados:** `dataset_validator` asigna directamente `source_records[source_id] = data`; un segundo archivo con el mismo ID sobrescribe al primero sin diagnóstico.
3. **Rutas del manifiesto:** se compara `scene_files`, pero no se resuelven ni verifican `annotation_file` e `image_file` de cada caso. Una ruta falsa o de traversal puede pasar.
4. **Adjudicación:** dos referencias iguales en `compared_version_ids` satisfacen el mínimo de dos elementos. No se exige que sean dos versiones distintas de la misma entidad.
5. **Procedencia:** se comprueba que la fuente de una cubierta exista, pero no que esté incluida entre las fuentes declaradas por los edificios vinculados.
6. **API directa:** cuando `source_ids` es `None` o vacío, la función presupone que la fuente de la escena existe. La API debe exigir un catálogo explícito para poder resolver referencias externas.

## Diseño de corrección

- Implementar en un paquete nuevo dentro de Paso25; no editar módulos Paso23.
- Conservar diagnósticos estructurados y códigos estables.
- Detectar duplicados antes de introducir registros en índices; nunca sobrescribir el primer registro.
- Resolver rutas del manifiesto como rutas relativas POSIX dentro del dataset; rechazar rutas absolutas, traversal, separadores inversos, symlinks y destinos fuera de la raíz.
- Exigir correspondencia de cada caso con su escena, fuente, anotación e imagen existentes.
- Parsear timestamps ISO-8601 con zona horaria; exigir que cada evento sea estrictamente posterior a su predecesor.
- Determinar el estado vigente por timestamp, no por posición en el array.
- Exigir al menos dos IDs de versión distintos para adjudicación; todas las versiones comparadas deben existir y pertenecer a la misma entidad que se adjudica.
- Exigir que la fuente de una cubierta esté incluida en las fuentes de todos los edificios vinculados.
- Si no se proporciona un catálogo de fuentes a la API directa, emitir `source_catalog_required`; no inferir que una fuente existe.

## Pruebas de aceptación

Cada uno de los seis defectos debe tener:
- Una prueba negativa que reproduce el comportamiento anterior.
- Una prueba positiva de datos válidos.
- Una comprobación del código de diagnóstico específico.
- Una prueba de integración a través de `validate_dataset` cuando corresponda.

Regresiones transversales:
- No se sobrescriben registros con IDs duplicados.
- Rutas relativas válidas siguen aceptándose.
- Symlinks y traversal se rechazan.
- Orden físico del array no cambia el resultado semántico si timestamps y relaciones son idénticos.
- Las 20 escenas sintéticas conservan su resultado esperado, salvo errores nuevos que se documenten y justifiquen.
- Los 10 esquemas Draft 2020-12 se conservan y se validan.
- La rasterización determinista no cambia.

## Puerta de salida

No declarar Paso25 COMPLETO hasta que:
1. Se ejecuten las pruebas originales de Paso23 sobre una copia de trabajo.
2. Pasen todas las pruebas de regresión Paso25.
3. Las seis pruebas independientes negativas fallen contra la implementación anterior y pasen contra la nueva.
4. Se valide el dataset sintético completo.
5. Se verifique que Paso22/Paso23/Paso24 no han sido modificados.
6. Se genere un manifiesto SHA-256 reproducible y un informe de auditoría.
7. Se documente cualquier incompatibilidad de contrato.

El trabajo no autoriza piloto real, entrenamiento, integración en Helios, merge ni publicación adicional.
