# Auditoría de rasterización

Se compararon las 20 PNG en `masks_step23` con un programa Paso 24 escrito en JavaScript. No importa ni llama al rasterizador Python auditado. La referencia implementa ray crossing y pertenencia explícita sobre segmentos; lee el PNG usando Node `zlib` y decodifica filtros PNG para recuperar cada valor L. Para cada centro `(x+0.5,y+0.5)`, incluye borde exterior, excluye borde/interior de agujero, une componentes MultiPolygon y limita la salida al rectángulo de la imagen.

**Resultado:** 20 máscaras, 0 errores de PNG, 0 dimensiones incorrectas y 0 píxeles distintos. La comparación cubre las geometrías realmente presentes en las escenas. La suite original de Paso 23 incluye expectativas concretas para centros de píxel, borde exterior, agujeros, MultiPolygon, máscara completa/vacía, exterior parcial y bytes PNG repetidos; se revisó el código de esas pruebas pero no se volvió a ejecutar toda la suite original. La implementación de referencia de Paso 24 es independiente y la comparación se repitió durante la auditoría con el mismo resultado agregado.

Alcance: los mismos vectores de Paso 23 son la entrada de ambas implementaciones; la comparación acredita que PNG coincide con el vector bajo la regla publicada, no la corrección humana del vector ni su alineación con una ortofoto. Los casos no caracterizan antialias, transformaciones de coordenadas ni reproyección porque el contrato no las implementa.

Código y salida: `audit_independent.js` y `independent_results.json`.
