from PIL import Image
import numpy as np
from shapely.geometry import shape,Polygon
from shapely import intersects_xy
from .geometry_validator import validate_geometry

PIXEL_RULE="Sample each pixel at its center (i+0.5,j+0.5). Outer ring boundary counts inside; hole interior and hole boundary count outside. Components combine by union."
def rasterize(g,width,height,allow_outside=False):
    errors=[x for x in validate_geometry(g,width,height,allow_outside=allow_outside) if x["severity"]=="error"]
    if errors:raise ValueError("Invalid geometry: "+"; ".join(x["code"]+": "+x["message"] for x in errors))
    x=np.arange(width,dtype=np.float64)+0.5
    y=np.arange(height,dtype=np.float64)+0.5
    xx,yy=np.meshgrid(x,y)
    result=np.zeros((height,width),dtype=bool)
    polygons=[g["coordinates"]] if g["type"]=="Polygon" else g["coordinates"]
    for rings in polygons:
        outer=Polygon(rings[0])
        included=intersects_xy(outer,xx,yy)
        for hole in rings[1:]:
            included &= ~intersects_xy(Polygon(hole),xx,yy)
        result |= included
    return Image.fromarray(np.where(result,255,0).astype(np.uint8),mode="L")
