
from PIL import Image
import numpy as np
from .geometry_validator import polys,inside
def rasterize(g,w,h):
 a=np.zeros((h,w),dtype=np.uint8)
 for p in polys(g):
  for y in range(h):
   for x in range(w):
    pt=(x+.5,y+.5)
    if inside(pt,p[0]) and not any(inside(pt,r) for r in p[1:]):a[y,x]=255
 return Image.fromarray(a,mode="L")
