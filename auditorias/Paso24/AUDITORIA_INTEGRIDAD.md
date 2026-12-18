# Auditoría de integridad

## Paso 23

Se leyó `MANIFIESTO_SHA256.csv` y se recalculó SHA-256/tamaño de cada ruta desde una rutina Node independiente del constructor Python. Resultado: 4.156 filas; 4.156 archivos reales; cero faltantes, mismatches o archivos adicionales. El propio manifiesto se excluye de su hash. Distribución: `.venv` 3.926; `.pytest_cache` 5; resto 225 entregables/documentos, código, esquemas, dataset, pruebas y reportes. La cifra 4.156 está dominada por binarios, bytecode, stubs y bibliotecas de `.venv`, no equivale a 4.156 archivos fuente/dataset.

## Paso 22

Se detectó y respetó el formato de columnas `path,sha256,bytes`. 124 entradas verificadas, cero rutas faltantes y cero hashes/tamaños distintos. Había 233 archivos físicos en total; los 109 no listados están bajo `backups`, `.pytest_cache` y `__pycache__`, exactamente las exclusiones declaradas en `scripts/build_sha256_manifest.py`. No hubo extras fuera de esas exclusiones.

La verificación no se limitó a comparar un manifiesto con sí mismo: cada hash se calculó desde los bytes actuales y el inventario real se comparó con la política de exclusión. Esto prueba igualdad con el manifiesto, no autoría criptográfica del manifiesto ni seguridad de las dependencias.

## Repositorio original

HEAD coincide con el conocido y la rama es `feature/roof-mapping`. `git diff --quiet` y `git diff --cached --quiet` devolvieron 0. `git status` mostró numerosos untracked ya existentes y warnings de permiso al enumerar algunos directorios; no se modificó ningún archivo del repo. La enumeración completa de untracked no se declara verificada por esta auditoría.

Resultado computado: `independent_results.json`; generador del informe: `audit_independent.js`.
