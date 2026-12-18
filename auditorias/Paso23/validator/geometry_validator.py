from __future__ import annotations
import math
from shapely.geometry import shape, mapping
from shapely.validation import explain_validity
from shapely import make_valid

def diagnostic(code,message,severity="error",**details):
    return {"layer":"geometry","severity":severity,"code":code,"message":message,"details":details or None}

def _polygons(g):
    if not isinstance(g,dict):return []
    typ=g.get("type");c=g.get("coordinates")
    if typ=="Polygon":return [c] if isinstance(c,list) else []
    if typ=="MultiPolygon":return c if isinstance(c,list) else []
    return []

def _walk_numbers(v):
    if isinstance(v,(list,tuple)):
        if len(v)>=2 and all(isinstance(x,(int,float)) and not isinstance(x,bool) for x in v):
            yield v
        else:
            for x in v:yield from _walk_numbers(x)

def validate_geometry(g,width,height,allow_outside=False):
    e=[]
    if not isinstance(width,int) or isinstance(width,bool) or width<=0 or not isinstance(height,int) or isinstance(height,bool) or height<=0:
        return [diagnostic("image_dimensions_invalid","Image width and height must be positive integers")]
    if not isinstance(g,dict) or g.get("type") not in ("Polygon","MultiPolygon"):
        return [diagnostic("geometry_type_unsupported","Expected GeoJSON Polygon or MultiPolygon")]
    polygons=_polygons(g)
    if not polygons or any(not p for p in polygons):
        e.append(diagnostic("geometry_empty","Geometry has no polygon components"));return e
    for pi,poly in enumerate(polygons):
        if not isinstance(poly,list) or not poly:
            e.append(diagnostic("polygon_rings_missing","Polygon has no rings",polygon_index=pi));continue
        for ri,ring in enumerate(poly):
            if not isinstance(ring,list) or len(ring)<4:
                e.append(diagnostic("ring_too_short","A linear ring requires at least four positions including closure",polygon_index=pi,ring_index=ri));continue
            coords=[]
            for pos,coordinate in enumerate(ring):
                if not isinstance(coordinate,(list,tuple)) or len(coordinate)!=2 or any(not isinstance(v,(int,float)) or isinstance(v,bool) for v in coordinate):
                    e.append(diagnostic("coordinate_invalid","Pixel positions must contain exactly two numeric ordinates",polygon_index=pi,ring_index=ri,position=pos));continue
                xy=(float(coordinate[0]),float(coordinate[1]));coords.append(xy)
                if not math.isfinite(xy[0]) or not math.isfinite(xy[1]):
                    e.append(diagnostic("coordinate_non_finite","Coordinate contains NaN or infinity",polygon_index=pi,ring_index=ri,position=pos))
            if len(coords)!=len(ring):continue
            if coords[0]!=coords[-1]:
                e.append(diagnostic("ring_not_closed","Linear ring first and last positions must match",polygon_index=pi,ring_index=ri))
            if len(set(coords[:-1]))<3:
                e.append(diagnostic("ring_degenerate","Ring must contain at least three distinct vertices",polygon_index=pi,ring_index=ri))
    if any(x["code"] in {"coordinate_invalid","coordinate_non_finite","ring_too_short","ring_not_closed","ring_degenerate","polygon_rings_missing"} for x in e):
        return e
    try:
        geom=shape(g)
    except Exception as exc:
        e.append(diagnostic("geometry_construction_failed",str(exc)));return e
    if geom.is_empty:
        e.append(diagnostic("geometry_empty","Geometry is empty"));return e
    if geom.geom_type not in ("Polygon","MultiPolygon"):
        e.append(diagnostic("geometry_type_unsupported",f"GEOS produced {geom.geom_type}"))
    if not geom.is_valid:
        e.append(diagnostic("geometry_invalid_topology",explain_validity(geom),reason=explain_validity(geom)))
    if geom.area<=0:
        e.append(diagnostic("geometry_zero_area","Polygonal geometry must have positive area"))
    minx,miny,maxx,maxy=geom.bounds
    outside=minx<0 or miny<0 or maxx>width or maxy>height
    if outside:
        e.append(diagnostic("geometry_outside_image","Geometry extends outside pixel-edge image domain [0,width] x [0,height]", "warning" if allow_outside else "error",bounds=[minx,miny,maxx,maxy],image=[width,height]))
    return e

def propose_repair(g):
    original=__import__("copy").deepcopy(g)
    try:geom=shape(g)
    except Exception as exc:
        return {"method":"shapely.make_valid","original":original,"proposal":None,"changed":False,"original_valid":False,"proposal_valid":False,"diagnostic":str(exc)}
    valid_before=bool(geom.is_valid)
    proposed=make_valid(geom)
    return {"method":"shapely.make_valid","original":original,"proposal":mapping(proposed),"changed":not geom.equals(proposed),"original_valid":valid_before,"proposal_valid":bool(proposed.is_valid),"diagnostic":None if proposed.is_valid else explain_validity(proposed)}
