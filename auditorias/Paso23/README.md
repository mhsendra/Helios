# Helios Roof Mapping — Paso 23

Endurecimiento independiente de los contratos y validadores del Paso 22. El directorio Paso 22 y el repositorio original se mantienen como solo lectura.

## Preparación

Desde PowerShell, en este directorio:

py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

Las versiones están fijadas y registradas en DEPENDENCIAS_Y_VERSIONES.md.

## Uso

.venv\Scripts\python.exe -m pytest -v
.venv\Scripts\python.exe -m validator.cli validate-schema --schemas schemas
.venv\Scripts\python.exe -m validator.cli validate-document --document synthetic_dataset\sources\src_01.json --schema source_image.schema.json --schemas schemas
.venv\Scripts\python.exe -m validator.cli validate --dataset synthetic_dataset
.venv\Scripts\python.exe -m validator.cli validate-geometry --dataset synthetic_dataset
.venv\Scripts\python.exe -m validator.cli rasterize --dataset synthetic_dataset --output synthetic_dataset\masks_step23
.venv\Scripts\python.exe -m validator.cli report --dataset synthetic_dataset --output reports
.venv\Scripts\python.exe -m validator.cli propose-repair --geometry-file tests\fixtures\invalid_bowtie.json --output reports\repair_proposal.json
.venv\Scripts\python.exe scripts\audit_reproducibility.py
.venv\Scripts\python.exe scripts\build_sha256_manifest.py

Los comandos de validación son de solo lectura. Rasterización y propuesta de reparación son operaciones explícitas y escriben en la ruta indicada. La propuesta no sustituye la geometría fuente.

## Contrato y límites

Draft 2020-12 real vía Draft202012Validator y FormatChecker. Las nueve entidades se enlazan mediante $ref registrados en el catálogo local. Shapely/GEOS valida geometrías y relaciones; errores de esquema y semántica se informan por capas distintas.

RoofRegion sigue siendo región visual; RoofFacet, una superficie visual candidata. No se verifican pendiente/elevación físicas. No se usaron datos reales, catastro, R29 ni entrenamiento.
