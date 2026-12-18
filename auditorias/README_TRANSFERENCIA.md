# Transferencia de auditorías para Paso25

## Propósito

Copia de trabajo seleccionada de las auditorías Paso22, Paso23 y
Paso24, preparada para inspección y corrección en una rama separada.

Esta transferencia no sustituye a los originales conservados en la
carpeta de congelación.

## Contenido

- Paso22: contratos, esquemas, validador, pruebas, documentación y
  dataset sintético.
- Paso23: implementación endurecida, esquemas, pruebas, casos
  adversariales, dataset sintético, informes y snapshots.
- Paso24: auditoría independiente, pruebas, resultados históricos y
  escenarios de reproducción de defectos.

## Exclusiones

- Entornos virtuales y dependencias instaladas.
- Cachés de ejecución y pruebas.
- Archivos compilados y binarios de dependencias.
- Backups e intentos intermedios de Paso22.
- Paso23/scripts/verify_protected_inputs.py, excluido porque contenía
  rutas locales y un inventario de rutas internas del repositorio.

## Reconciliación de la transferencia

La transferencia inicial contenía 610 archivos, verificados por
SHA-256 contra sus originales.

Reconciliación posterior al saneamiento:

- 595 archivos conservan el contenido inicial.
- 14 archivos fueron modificados deliberadamente por anonimización
  y portabilidad.
- 1 archivo fue excluido deliberadamente por privacidad.
- 4 archivos adicionales eran caché de pytest y no forman parte
  del paquete publicable.

Los 4 archivos de caché se excluyen del manifiesto actual.

Inventario físico observado antes de excluir la caché:

- Paso22: 125 archivos, 134637 bytes.
- Paso23: 208 archivos, 1019925 bytes.
- Paso24: 280 archivos, 410296 bytes.
- Total: 613 archivos, 1564858 bytes.

## Pruebas ejecutadas en la transferencia

- Paso22: 17 pruebas superadas.
- Paso23: 30 pruebas superadas en entorno virtual aislado,
  con código de salida 0.
- Paso24: 2 pruebas de dataset, 2 pruebas semánticas y 8 pruebas
  independientes superadas.
- Auditoría JavaScript: 10 esquemas, 68 referencias, 0 referencias
  sin resolver, 20 máscaras comparadas y 0 diferencias.

Las pruebas independientes reproducen seis defectos de Paso23:
cronología de eventos, unicidad de IDs de fuentes, rutas de manifiesto,
adjudicación entre versiones, coherencia de procedencia y validación
de referencias sin catálogo.

Que las pruebas de reproducción terminen correctamente significa
que los defectos se han reproducido; no significa que estén corregidos.

## Evidencia histórica

Paso24/independent_results.json se conserva sin modificar.

Su resultado fue generado originalmente el 17-12-2026 a las
15:32:56 UTC. Sus verificaciones de manifiestos se refieren a los
árboles originales, no a esta transferencia reducida y saneada.

La reejecución independiente de la transferencia generó un informe
temporal separado y no modificó esa evidencia.

## Integridad

El manifiesto MANIFIESTO_TRANSFERENCIA_SHA256.csv se regenera para
los archivos actuales de Paso22, Paso23 y Paso24.

Se excluyen del manifiesto:
- El propio manifiesto.
- Cachés y directorios temporales.
- Entornos virtuales.
- Archivos compilados y dependencias binarias.

El manifiesto actual acredita la integridad de esta copia en el
momento de su generación; no afirma identidad con los originales
cuando se han documentado modificaciones deliberadas.

## Limitaciones y estado

El dataset es sintético y 2D. No acredita precisión sobre cubiertas
reales, reconstrucción física, generalización geográfica ni
rendimiento fotovoltaico.

La auditoría Paso24 rechazó iniciar un piloto con datos reales.
No se autoriza entrenamiento ni integración en Helios por el mero
hecho de completar esta transferencia.

Esta carpeta está preparada para trabajo técnico controlado.
Su publicación en el repositorio público requiere revisión y
autorización explícitas.
