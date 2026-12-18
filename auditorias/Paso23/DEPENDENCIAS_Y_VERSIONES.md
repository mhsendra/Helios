# Dependencias y versiones

Entorno de ejecución Paso 23: .venv local, con include-system-site-packages=false. Python 3.14.6. Se comprobó que los imports jsonschema, Shapely, Pillow, NumPy y pytest provienen de .venv\Lib\site-packages.

Dependencias directas fijadas en requirements.txt:
- jsonschema 4.26.0
- referencing 0.37.0
- Shapely 2.2.0; GEOS 3.14.1
- Pillow 12.1.0
- NumPy 2.3.5
- pytest 9.2.0

Dependencias transitivas instaladas localmente: attrs 26.1.0, jsonschema-specifications 2025.9.1, rpds-py 2026.9.1, pluggy 1.7.0, iniconfig 2.3.1, packaging 26.4, Pygments 2.21.0 y colorama 0.4.6.

Instalación reproducible: py -m venv .venv; .venv\Scripts\python.exe -m pip install -r requirements.txt. La ejecución Paso 23 no modificó paquetes del Python global.
