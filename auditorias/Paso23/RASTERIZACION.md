# Rasterización

La máscara PNG se deriva del vector; no es fuente de verdad.

- Origen: esquina superior izquierda.
- X crece a la derecha; Y hacia abajo.
- Dominio de coordenadas: [0,W] × [0,H].
- Cada píxel se muestrea exactamente en (i+0.5,j+0.5).
- Se incluye un centro sobre el borde exterior del polígono.
- Se excluyen centros dentro o sobre el borde de un agujero.
- Componentes MultiPolygon se combinan por unión.
- Modo PNG L; 0 exterior y 255 interior; sin antialias.
- El raster recorta de forma natural al dominio de salida solo cuando se solicita rasterize(..., allow_outside=True). El validador normal informa fuera de imagen como error y no modifica el vector.

Entradas inválidas se rechazan con ValueError. El rasterizador usa operaciones vectorizadas de Shapely y NumPy. La reproducibilidad queda ligada a versiones fijadas en requirements.txt; las pruebas comparan bytes/hash entre ejecuciones y cubren máscara completa, máscara vacía, bordes, agujeros, MultiPolygon y fuera de imagen.
