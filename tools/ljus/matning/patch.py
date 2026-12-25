import sys; import numpy as np
from PIL import Image
KORT=[.03,.06,.1,.16,.24,.34,.46,.6]
lin=lambda v:np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
# koordinater i kontaktarkets ruta, 812 px bred: (x0,y0,x1,y1)
P={"vittra":{},
"vitputs":{"SO Kyrka fasad":(120,245,150,290),"SO Kyrka torn":(135,175,150,195),"v Kyrka gul":(332,250,345,295),"v 1I08t vit":(615,310,640,322)},
"gul":{"SO Station gul":(1070-812,300,1090-812,320),"SO Station foder":(1100-812,250,1106-812,280),"v 1I03 gul":(1240-812,310,1280-812,325),"SO Sjobod gul":(1354-812,300,1372-812,312),"v Town gul":(1500-812,262,1530-812,272),"v Town gavel":(1417-812,270,1422-812,300)},
"lamell":{"SO Lamell fasad":(930-812,780-571,950-812,860-571),"SO Lamell fasad2":(1130-812,845-571,1200-812,853-571),"v Prefab vit":(1420-812,810-571,1435-812,840-571),"v Prefab vit2":(1545-812,815-571,1570-812,822-571)},
"radhus":{"v 1L03 gul":(680,840-571,770,890-571)},
"hall":{"SO Hall gra":(122,1430-1142,155,1465-1142),"v Ware":(500,1430-1142,530,1465-1142),"SO tak":(100,1412-1142,380,1420-1142),"v tak":(470,1412-1142,750,1420-1142)},
"hallrod":{"SO Hall rod":(925-812,1435-1142,945-812,1462-1142),"SO vit port":(1130-812,1445-1142,1160-812,1468-1142),"v port":(1505-812,1440-1142,1535-812,1464-1142)},
"fabrik":{"SO Fabrik gavel":(85,1905-1713,150,1930-1713),"v Fabrik torn":(445,1905-1713,490,1935-1713),"SO bjalke":(105,1940-1713,290,1945-1713),"v bjalke":(480,1940-1713,660,1945-1713)},
"skola":{"SO Skola tegel":(865-812,1990-1713,1200-812,1996-1713),"v Barrack":(1240-812,1990-1713,1570-812,1996-1713)},
"torn":{"SO Svamp":(250,150,290,280),"SO Tegel":(465,160,520,280)},
"ladugard":{"SO puts":(880-812,315,905-812,325),"SO rod":(1062-812,285,1082-812,325),"v Barn vit":(1330-812,290,1375-812,325),"v Barn":(1535-812,290,1590-812,325)},
"mackhus":{"SO Mack vagg":(873-812,840-571,882-812,888-571),"SO Mack teal":(870-812,808-571,960-812,820-571),"v Mack plat":(1400-812,840-571,1425-812,885-571),"v rod":(1310-812,836-571,1315-812,890-571)},
"butik":{"SO tegel":(65,1430-1142,75,1465-1142),"SO tak":(90,1395-1142,370,1415-1142),"v Shop":(425,1425-1142,437,1470-1142)},
"villa":{"v 1I04 rod":(1475-812,1452-1142,1485-812,1465-1142),"SO villa vit":(910-812,1448-1142,925-812,1452-1142),"SO tegelgavel":(1010-812,1435-1142,1030-812,1460-1142)},
"falu":{"SO Tra falu":(120,2010-1713,150,2028-1713),"v Tra":(290,2010-1713,325,2028-1713),"SO Gard falu":(405,2005-1713,425,2015-1713),"v Gard gul":(570,2005-1713,585,2030-1713),"SO sockel":(75,2034-1713,200,2038-1713),"v sockel":(245,2034-1713,355,2038-1713)},
"smatt":{"SO garage gul":(1475-812,1995-1713,1500-812,2030-1713),"v Shed02":(1115-812,2010-1713,1145-812,2035-1713)}}
def las(mapp,g):
    im=Image.open(rf"Q:\Claude\skandinaviska objekt\.tmp\ljus2\{mapp}\{g}.png").convert("RGB").crop((354,121,1259,758)); return lin(np.asarray(im,float)/255)
if __name__=="__main__":
    for g,Q in P.items():
        a=las(sys.argv[1],g); s=905/812; K=[]
        for n in range(8): x=int((178+n*65)*s); y=int(405*s); K.append(a[y-10:y+10,x-12:x+12].reshape(-1,3).mean(0))
        K=np.array(K)
        for n,b in Q.items():
            p=a[int(b[1]*s):max(int(b[3]*s),int(b[1]*s)+2),int(b[0]*s):int(b[2]*s)].reshape(-1,3); e=np.array([np.interp(p[:,k],np.r_[0,K[:,k]],np.r_[0,KORT]) for k in range(3)]).T
            l=e@[.2126,.7152,.0722]; print(f"{g:9}{n:18} albedo {l.mean():.3f}  p10 {np.percentile(l,10):.3f} p90 {np.percentile(l,90):.3f}  rgb {e.mean(0).round(3)}")
