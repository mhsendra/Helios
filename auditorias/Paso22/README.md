# Helios Roof Mapping — Paso 22

Base independiente de contratos versionados, validación y dataset sintético.

## Comandos

py -m pytest -v
py -m validator.cli validate-schema --schemas schemas
py -m validator.cli validate --dataset synthetic_dataset
py -m validator.cli validate-geometry --dataset synthetic_dataset
py -m validator.cli rasterize --dataset synthetic_dataset --output synthetic_dataset/masks
py -m validator.cli report --dataset synthetic_dataset --output reports
py scripts\audit_reproducibility.py
py scripts\illustrate_synthetic_dataset.py
py scripts\build_sha256_manifest.py

Draft declarado: JSON Schema 2020-12. El validador incluido implementa un subconjunto y no acredita conformidad completa. Las geometrías representan anotación visual en píxeles. RoofRegion es región visual; RoofFacet es superficie visual candidata. La geometría física requiere evidencia independiente. No se usaron R29 ni catastro. Los ejemplos sintéticos no acreditan precisión real ni justifican entrenamiento.

Para extensión LiDAR futura, guardar evidencia independiente con CRS, unidades, incertidumbre, procedencia y vínculo explícito; no inferirla de los faldones visuales.

Consulte INFORME_PASO22.md para los resultados y límites. Las copias internas de construcción están bajo backups/ y se excluyen del manifiesto de entrega.
