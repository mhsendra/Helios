
import math
def polys(g):
 c=g.get("coordinates",[]) if isinstance(g,dict) else []
 return [c] if g.get("type")=="Polygon" else c if g.get("type")=="MultiPolygon" else []
def inside(p,r):
 x,y=p;z=False
 for a,b in zip(r,r[1:]):
  if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:z=not z
 return z
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def hit(a,b,c,d):return cross(a,b,c)*cross(a,b,d)<0 and cross(c,d,a)*cross(c,d,b)<0
def validate_geometry(g,w,h):
 e=[]
 if not isinstance(g,dict) or g.get("type") not in ("Polygon","MultiPolygon"):return ["unsupported geometry type"]
 pp=polys(g)
 if not pp:return ["empty geometry"]
 for pi,p in enumerate(pp):
  if not p:return [f"polygon {pi} has no rings"]
  rr=[]
  for ri,r in enumerate(p):
   if len(r)<4:e.append(f"ring {ri} needs four points");continue
   try:q=[(float(x),float(y)) for x,y,*_ in r]
   except Exception:e.append("invalid/non-finite coordinate");continue
   if any(not math.isfinite(x+y) for x,y in q):e.append("non-finite coordinate")
   if any(x<0 or x>w or y<0 or y>h for x,y in q):e.append("coordinate outside image")
   if q[0]!=q[-1]:e.append("open ring")
   if abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q,q[1:])))<1e-9:e.append("zero area")
   n=len(q)-1
   for i in range(n):
    for j in range(i+2,n):
     if i==0 and j==n-1:continue
     if hit(q[i],q[i+1],q[j],q[j+1]):e.append("self-intersection");break
   rr.append(q)
  if rr:
   for hole in rr[1:]:
    if hole and not inside(hole[0],rr[0]):e.append("hole outside exterior")
 return sorted(set(e))
