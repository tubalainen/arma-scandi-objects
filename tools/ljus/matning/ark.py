import sys
from pathlib import Path
from PIL import Image,ImageDraw
R=Path(r"Q:\Claude\skandinaviska objekt\.tmp\ljus2"); ut,mapp,kol=sys.argv[1],sys.argv[2],int(sys.argv[3]); W=1800//kol
def klipp(im): return im.crop((354,121,1259,758)) if im.size[0]<2000 else im.crop((520,120,1930,1048))
I=[(n,klipp(Image.open(R/mapp/f"{n}.png").convert("RGB"))) for n in sys.argv[4:]]
h=int(W*I[0][1].size[1]/I[0][1].size[0]); a=Image.new("RGB",(W*kol,h*((len(I)+kol-1)//kol)))
for i,(n,im) in enumerate(I):
    p=(i%kol*W,i//kol*h); a.paste(im.resize((W,h),Image.LANCZOS),p); ImageDraw.Draw(a).text((p[0]+8,p[1]+6),n,fill="red",font_size=26)
a.save(R/ut)
