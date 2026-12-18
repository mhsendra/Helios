from pathlib import Path
import json,hashlib
from PIL import Image,ImageDraw
R=Path(__file__).parents[1]
srcdir=R/"synthetic_dataset/sources"
ann=R/"synthetic_dataset/annotations"
for i in range(1,21):
    sid=f"src_{i:02}"; scene=json.loads((ann/f"scene_{i:02}.json").read_text(encoding="utf-8"))
    p=srcdir/(sid+".png")
    im=Image.open(p).convert("RGB");d=ImageDraw.Draw(im)
    if i in (1,3,4,6,7,8,9,10,12,13,20):
        d.line((20,48,105,48),fill=(245,220,170),width=2)
    if i==2:
        for xy in (((20,18),(62,48)),((105,18),(62,48)),((20,78),(62,48)),((105,78),(62,48))):
            d.line(xy,fill=(245,220,170),width=2)
    if i==7:
        d.polygon([(52,46),(62,32),(74,46)],fill=(130,75,68),outline=(45,35,35))
        d.rectangle((57,46,69,60),fill=(110,180,205),outline=(35,45,50),width=2)
    if i==8:
        d.rectangle((58,27,70,42),fill=(115,75,60),outline=(35,30,30),width=2)
        d.rectangle((56,25,72,29),fill=(70,55,50))
    if i==9:
        d.rectangle((47,36,72,52),fill=(100,180,210),outline=(35,50,60),width=2)
        d.line((59,36,59,52),fill=(235,245,245),width=2)
    if i==10:
        for y in (30,48,64):
            for x in (38,58,78):
                d.rectangle((x,y,x+13,y+8),fill=(35,90,145),outline=(190,220,235),width=1)
    if i==13:
        for x in range(24,103,10):d.line((x,46,min(x+5,104),46),fill=(255,235,80),width=2)
    if i==14:
        d.rectangle((24,35,58,72),fill=(205,185,155),outline=(70,60,55),width=2)
        d.rectangle((70,35,104,72),fill=(205,185,155),outline=(70,60,55),width=2)
        for x in (31,78):d.rectangle((x,43,x+9,53),fill=(120,175,195))
    if i==19:
        d.rectangle((45,39,81,59),fill=(215,225,230),outline=(100,110,120),width=1)
    if i==20:
        d.line((60,22,60,72),fill=(255,235,80),width=3)
    im.save(p,format="PNG",optimize=False)
    rec=srcdir/(sid+".json");s=json.loads(rec.read_text(encoding="utf-8"))
    s["sha256"]=hashlib.sha256(p.read_bytes()).hexdigest()
    rec.write_text(json.dumps(s,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
p=ann/"scene_20.json";s=json.loads(p.read_text(encoding="utf-8"))
coords=s["roofs"][1]["geometry"]["coordinates"][0]
for pt in coords:
    if pt[0]==68:pt[0]=60
s["roofs"][0]["boundaries"][0]["geometry"]["coordinates"]=[[60,22],[60,72]]
p.write_text(json.dumps(s,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
