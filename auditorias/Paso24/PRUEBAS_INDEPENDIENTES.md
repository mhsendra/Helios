# Pruebas independientes — Paso 24

## Batería

`independent_test_suite.py` contiene ocho pruebas escritas para esta auditoría; `independent_dataset_probes.py` añade dos mutaciones en copias del dataset bajo Paso 24; `independent_semantic_probes.py` añade dos casos mínimos semánticos. No se copiaron funciones de prueba de Paso 23; las llamadas al objeto auditado se comparan con expectativas explícitas y casos construidos independientemente. Resultado final: 12 aprobadas.

`audit_independent.js` es una segunda implementación para raster: rule crossing de punto en anillo, inclusión explícita de bordes, decodificación PNG con Node/zlib y comparación celda a celda. Resultado: 20 máscaras, cero diferencias.

## Reproducción

Desde PowerShell, con el entorno ya existente de Paso 23, en modo lectura y bytecode apagado:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$py='python'
& $py -B .\independent_test_suite.py
& $py -B .\independent_dataset_probes.py
& $py -B .\independent_semantic_probes.py
node .\audit_independent.js
```

El segundo y tercer script solo crean/modifican sus datasets clonados dentro de la carpeta Paso 24. Las salidas exactas están en `independent_tests.txt`, `independent_dataset_probes.txt`, `independent_semantic_probes.txt` e `independent_results.json`.
