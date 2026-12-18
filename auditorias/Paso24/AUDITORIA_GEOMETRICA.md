# Auditoría geométrica

Se verificó la implementación contra Shapely 2.2.0 / GEOS 3.14.1 con pruebas creadas en Paso 24. Las pruebas distinguieron: contacto de dos faldones sobre una línea (válido), solape de área positiva (`facet_overlap`), separación que deja hueco (`facet_coverage_gap`) y bow-tie/autointersección (`geometry_invalid_topology`). `hole_outside` se encuentra en los fixtures y la validez GEOS también detecta ese caso. Anillos abiertos, degenerados, vacíos, no finitos y fuera de imagen tienen rutas de diagnóstico separadas.

`roof_region_overlap` rechaza área compartida por dos regiones y la política recomienda una región N:M si varios edificios comparten cubierta. Los faldones deben cubrir el RoofRegion salvo incertidumbres explícitas. Los elementos auxiliares que sobresalen emiten warning y siguen siendo válidos según la política declarada. Las líneas compartidas deben coincidir con límites de las entidades referidas; IDs faltantes o duplicados del boundary se diagnostican.

Las reglas y tolerancias (1e-8 px² y 1e-7 px) son decisiones fijas del dominio, no derivadas de resolución ni calibración. Una diferencia menor a tolerancia se trata como contacto/no solape; el proyecto no aporta estudio de sensibilidad de esas magnitudes. El código trabaja en pixel_edge_xy_v1, 2D; no infiere pendiente física o altura.

Limitaciones de integración: el topólogo no puede hacer cumplir todas las asociaciones entre identidad y procedencia; se detectó que un RoofRegion puede pertenecer a un Building cuya lista de fuentes no contiene la fuente de ese techo (P24-005). IDs se guardan en mapas planos por `ident`; IDs cruzados entre tipos podrían colisionar en esos mapas aunque las referencias sean tipadas. Los diagnósticos geométricos identifican entidad, pero no siempre el índice/pointer de la geometría problemática.

**Resultado:** las pruebas topológicas solicitadas en este conjunto sintético separan las cinco situaciones principales; las reglas son razonables para geometría visual 2D, con asociaciones semánticas y tolerancias pendientes para uso real.
