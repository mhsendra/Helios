# Validación geométrica y topológica

Shapely 2.2.0 usa GEOS 3.14.1. El validador acepta Polygon y MultiPolygon 2D en coordenadas pixel_edge_xy_v1. Comprueba anillos cerrados, cantidad de vértices distintos, finitud, geometría vacía, área, validez GEOS, explicación de invalidez y dominio de imagen. Los componentes MultiPolygon que se solapan quedan inválidos según GEOS.

## Reglas entre entidades

- Cada RoofFacet debe estar contenido por su RoofRegion.
- Los interiores de dos faldones del mismo techo no pueden solaparse en área positiva; un contacto compartido por línea se acepta.
- Los faldones deben cubrir la región RoofRegion; las zonas sin faldón requieren UncertaintyRegion explícita.
- Una cubierta plana puede no tener faldones y no admite apparent_slope.
- Dos RoofRegion distintas con solape de área generan error; una cubierta compartida por edificios se expresa como una sola región N:M.
- RoofElement completamente contenido es válido. Si sobresale parcialmente, se conserva y se emite advertencia revisable porque los elementos auxiliares pueden solaparse con la cubierta.
- Límites compartidos se guardan una vez y deben coincidir con las fronteras de las dos entidades referenciadas.
- Incertidumbre no recorta ni modifica automáticamente la geometría de cubierta.

Umbrales topológicos: área 1e-8 píxel² y longitud 1e-7 píxel para comparación de límites; se fijan en el módulo y las pruebas.

## Propuestas de reparación

propose_repair devuelve original, resultado de shapely.make_valid, método, validez antes/después, cambio y explicación. No reemplaza entidades. La CLI escribe a una ruta separada. validate y rasterize nunca reparan geometrías.

RoofRegion/RoofFacet siguen siendo geometrías visuales. GEOS 2D no verifica faldones físicos, elevación, pendiente ni orientación.
