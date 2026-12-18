# Paso 25 — corrección de integridad y trazabilidad

Implementación aislada de las correcciones identificadas por la auditoría independiente Paso24.

## Preservación

- Paso22, Paso23 y Paso24 son evidencia histórica y no deben editarse.
- Los módulos corregidos viven en `Paso25/validator`.
- El dataset y los esquemas de referencia se leen desde Paso23; no se modifican.
- Solo se utiliza el dataset sintético 2D.
- No se permite piloto real, R29, catastro, entrenamiento ni integración en Helios.

## Entorno

Desde `auditorias/Paso25`, utilizar el entorno virtual ya preparado para Paso23 o crear uno separado:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Pruebas Paso25

Desde esta carpeta:

```powershell
.venv\Scripts\python.exe -m pytest -v tests
```

## Regresión de Paso23 contra la implementación Paso25

Desde esta carpeta, la configuración pytest añade Paso25 al import path. Ejecutar:

```powershell
.venv\Scripts\python.exe -m pytest -v ..\Paso23\tests
```

La carpeta `tests/step23_compat` contiene una copia de la batería de compatibilidad Paso23, adaptada para ejecutar contra el paquete Paso25 y leer fixtures/dataset de Paso23. Ejecutar `tests` ejecuta las regresiones Paso25 y esa batería de compatibilidad.

## Auditoría independiente de rasterización y esquemas

Desde esta carpeta:

```powershell
node .\audit_independent.js
```

El script compara las 20 máscaras sintéticas píxel a píxel, valida los 10 esquemas y escribe su informe temporal fuera del repositorio.

## Validación de esquemas y dataset

```powershell
.venv\Scripts\python.exe -m validator.cli validate-schema --schemas ..\Paso23\schemas
.venv\Scripts\python.exe -m validator.cli validate --dataset ..\Paso23\synthetic_dataset
```

## Estado

La implementación está en fase de validación. Los commits remotos representan cambios en curso, no certificación de corrección. Requiere ejecución local de las suites Python y Node, revisión de resultados, verificación de los seis defectos y manifiesto SHA-256 antes de declararse completa. Los commits remotos de esta carpeta son trabajo en curso, no certificación de corrección.
