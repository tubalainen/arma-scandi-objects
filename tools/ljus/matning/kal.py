"""Mätvärldar: våra hus bredvid spelets, med gråskala i varje bild. python kal.py torr|kor [könamn] [mapp]"""
import sys,os,re,math,json,time,hashlib
from pathlib import Path
R=Path(r"Q:\Claude\skandinaviska objekt"); sys.path[:0]=[str(R/"tools/gm"),str(R/"tools/objektlista"),str(R/".tmp/ljus2")]; os.chdir(R)
import run_gm as r, gen_objektlista as G
from run_gm import wb
sys.stdout.reconfigure(encoding="utf-8",errors="replace")
r.SESSION=sys.argv[2] if len(sys.argv)>2 else "nordic-ljus103"
UTM=R/".tmp/ljus2"/(sys.argv[3] if len(sys.argv)>3 else "kal")
VET={}
for l in (R/".tmp/ljus2/vet.txt").read_text(encoding="utf-8").splitlines():
    if l.startswith("{"): VET.setdefault(l.split("/")[-1][:-3].lower(),l)
OBJ={x["namn"]:x for x in r.objekt()}
M,GR=r.matt(); mark=lambda x:GR[min(GR,key=lambda k:abs(k-x))]
gid=lambda s:hashlib.md5(s.encode()).hexdigest()[:16].upper()
KORT=[.03,.06,.1,.16,.24,.34,.46,.6]            # effektivt albedo på korten
def emat(namn,t):
    rel=f"Assets/SO_Kal/{namn}.emat"; r.write(r.KOPIA/rel,t); r.write(r.KOPIA/(rel+".meta"),r.meta(gid(namn),rel,"EMATResourceClass")); return f"{{{gid(namn)}}}{rel}"
PL='"{9C568F5695FC2681}Assets/_SharedData/Plaster/ST_Plaster_Clean_White_01_BCR.edds"'; PLN='"{A48E34C44C8B741F}Assets/_SharedData/Plaster/ST_Plaster_Clean_White_01_NMO.edds"'
kort=[emat(f"SO_Kal_Kort{i}",f'MatPBRMulti {{\n Color_1 {k/.686:.4f} {k/.686:.4f} {k/.686:.4f} 1\n BCR_1 {PL}\n NMO_1 {PLN}\n Metalness_1 0\n}}\n') for i,k in enumerate(KORT)]
MA='"{6390F3AA091C74E1}Assets/_SharedData/Metal/ST_MetalPaint_Mate_1m_BCR.edds"'; MAN='"{E33A5A9E39D9E660}Assets/_SharedData/Metal/ST_MetalPaint_Mate_1m_NMO.edds"'
CO='"{BB440784A103CB06}Assets/_SharedData/Metal/ST_MetalPaint_Coated_1m_BCR.edds"'; CON='"{839CBC1678749998}Assets/_SharedData/Metal/ST_MetalPaint_Coated_1m_NMO.edds"'
DM=lambda n,g:f'"{{{g}}}Assets/_SharedData/DetailMask/{n}.edds"'
DIRT1,DIRT2,LEAK,PAINT=DM("ST_Dirt_01_Mask1","A074608E879A25CB"),DM("ST_Dirt_02_Mask1","8A50472D717443E4"),DM("ST_Leaks_03_Mask1","FC2938952113721E"),DM("ST_Paint_peeling_03_Mask1","A3B4218CCE57A275")
def slit(c,v):
    f=" ".join(f"{x:.4f}" for x in c); d=" ".join(f"{x*.45:.4f}" for x in (c[0],c[1]*.93,c[2]*.8))
    bas=f" Color_1 {f} 1\n BCR_1 {CO}\n NMO_1 {CON}\n Metalness_1 0\n Roughness_1 1.6\n"
    dirt=f" DirtOpacity 0.8\n DirtLayerSharpness 0.6\n DirtColor 0.09 0.078 0.062 1\n DirtRoughness 1\n DirtMaskMap {DIRT1}\n DirtUVTransform MatUVTransform \"{{415B68370FC0F06F}}\" {{\n  TilingU 1\n  TilingV 1\n }}\n"
    mud=f" MudOpacity 0.8\n MudColor 0.15 0.14 0.13 1\n MudMetalness 0\n MudBCRMap {PL}\n MudMaskMap {LEAK}\n"
    l2=lambda mask,o,s:f" Enabled_2 1\n Color_2 {d} 1\n BCR_2 {CO}\n NMO_2 {CON}\n MaskSharpness_2 {s}\n MaskOffset_2 {o}\n Mask_2 {mask}\n Roughness_2 1.8\n Metalness_2 0\n"
    return "MatPBRMulti {\n"+{"platt":"","dirt":dirt,"mud":mud,"l2a":l2(DIRT2,0,2),"l2b":l2(LEAK,0.3,1.5),"l2c":l2(PAINT,-0.3,3)}[v]+bas+"}\n"
VAR=["nu","platt","dirt","mud","l2a","l2b","l2c"]
KIOSK={"Panel":("SO_Smaobjekt_Panel_A6A6012C3D5F0EDC",(.2,.195,.175)),"Vit":("SO_Smaobjekt_Vit_FCFF38A410B1FBFC",(.2,.2,.19)),"Trim":("SO_Smaobjekt_Trim_5894A3FDA4BC5C7F",(.2,.2,.19)),"Rod":("SO_Smaobjekt_Rod_37C79D1EC9A18E5B",(.19,.012,.012))}
def variant(v):
    if v=="nu": return ""
    rows="".join(f'     MaterialAssignClass "{{{gid(v+k)}}}" {{\n      SourceMaterial "{s}"\n      AssignedMaterial "{emat(f"SO_Kal_{v}_{k}",slit(c,v))}"\n     }}\n' for k,(s,c) in KIOSK.items())
    return f' components {{\n  MeshObject "{{506EDA9D46FC6C06}}" {{\n   Materials {{\n{rows}   }}\n  }}\n }}\n'
# grupper: (bildnamn, [objekt eller (objekt, yaw)])
GRUPP=[("vittra",["SO_Sjobod_01_Vit","House_Village_E_1I02_White","SO_Garage_Vit","Garage_E_01","House_Village_E_1I06_White"]),
 ("vitputs",["SO_Kyrka_Landsort","ChurchSmall_E_01","House_Village_E_1I08t_White"]),
 ("gul",["SO_Station_01","House_Village_E_1I03_Yellow","SO_Sjobod_01_Gul","House_Town_E_2I02_Yellow"]),
 ("radhus",["SO_Radhus_4","House_Village_E_1L03t_Yellow"]),
 ("lamell",["SO_Lamellhus_3van","House_Prefab_2I01_v1"]),
 ("hall",["SO_Maskinhall_Ljusgra","Warehouse_01_V2"]),("hallrod",["SO_Maskinhall_Falu","Warehouse_01"]),
 ("fabrik",["SO_Fabrik","FactoryHall_E_01"]),("skola",["SO_Skola_Tegel_UtanKlotter","Barracks_USSR_03_brick"]),
 ("torn",["SO_Vattentorn_Svamp","SO_Vattentorn_Tegel","WaterTower_01"]),
 ("ladugard",["SO_Ladugard_01","Barn_E_01_White","Barn_E_01"]),
 ("mack",["SO_Bensinstation_Mackapar","FuelStation_E_01_V1"]),("mackhus",["SO_Bensinstation_Butik","FuelStation_E_01_building"]),
 ("butik",["SO_Lanthandel_01","ShopModern_E_01"]),
 ("villa",["SO_Villa60_TegelRod","SO_Villa60_PanelGul","SO_Villa60_PanelBrun","House_Village_E_1I04sr_red"]),
 ("falu",["SO_House_Wooden_E_1I01_Falu","House_Wooden_E_1I01","SO_FarmHouse_E_1L01_Falu","FarmHouse_E_1L01"]),
 ("smatt",["SO_Friggebod_Falu","SO_Vedbod_Falu","Shed_02_Square","SO_Forrad_Falu","SO_Forrad_Liten_Falu","SO_Carport_01","SO_Garage_Gul"]),
 ("sjo",["SO_Bathus_01","SO_Sjobod_01","SO_Bathus_01_Gra","SO_Sjobod_01_Gra","Shed_01"]),
 ("sma",["SO_Korvkiosk_01","NewspaperBooth_E_01_RedWhite","NewspaperBooth_E_01_Grey","SO_Telefonkiosk_01","SO_Busskur_Tra_01","SO_Dass_01","SO_Busskur_Glas_01"])]
if os.environ.get("KAL_VAR","1")=="1": GRUPP+=[("slit1",[("K","nu"),("K","platt"),("K","dirt"),("K","mud")]),("slit2",[("K","l2a"),("K","l2b"),("K","l2c"),"NewspaperBooth_E_01_Grey"])]
GRUPP+=[("nara",[("R","SO_Korvkiosk_01"),("R","NewspaperBooth_E_01_Grey"),("R","SO_Bensinstation_Butik"),("R","SO_Bensinstation_Skarmtak")])]
if os.environ.get("KAL_BARA"): GRUPP=[g for g in GRUPP if g[0] in os.environ["KAL_BARA"].split(",")]
def info(o):
    if isinstance(o,tuple) and o[0]=="R":
        q=list(info(o[1])); q[4]=(q[4]+180)%360; return tuple(q)
    if isinstance(o,tuple): x=OBJ["SO_Korvkiosk_01"]; ext=variant(o[1])
    else: x=OBJ.get(o); ext=""
    if x:
        b=M[x["res"]]; return x["res"],b["mins"],b["maxs"],b["rel"],r.YAW.get(x["namn"],x["yaw"])%360,ext,b["klass"]
    res=VET[o.lower()]; k,xob,rel,_=G.prefab(res.split("}",1)[1]); b=G.bounds(xob) if xob else G.samling(res.split("}",1)[1])
    return res,b[:3],b[3:],bool(rel),180,ext,k
DJUP={}
def bygg():
    varld,rader,shots,x0,w=[],[],[],1445.0,0
    def stang():
        nonlocal rader,w,x0
        if rader:
            n=f"SO_Kal_{w}"; r.varld(n,gid(n),"{C7DC72AF0AE17724}worlds/Arland/EmptyArland.ent","".join(rader)); varld.append(n)
        rader=[]; w+=1; x0=1445.0
    for g,L in GRUPP:
        I=[]
        for o in L:
            res,lo,hi,rel,yaw,ext,k=info(o); a=math.radians(yaw)
            H=[(cx*math.cos(a)+cz*math.sin(a),-cx*math.sin(a)+cz*math.cos(a)) for cx in(lo[0],hi[0]) for cz in(lo[2],hi[2])]
            I.append((o,res,rel,yaw,ext,k,min(p[0] for p in H),max(p[0] for p in H),min(p[1] for p in H),hi[1],max(p[1] for p in H)-min(p[1] for p in H)))
        DJUP[g]=[i[10] for i in I]
        B=sum(i[7]-i[6] for i in I)+2.5*(len(I)-1)
        if x0+B>1718: stang()
        d=max(B/2/787*2*787/905*1.04+0, max(i[9] for i in I)*1.5, 9); d=max(d,B/905*787*1.04)
        x=x0
        for n,i in enumerate(I):
            px=x-i[6]; y=0.0 if i[2] else mark(px)
            rader.append(f'{i[5]} KAL_{g}_{n} : "{i[1]}" {{\n{i[4]} coords {px:.3f} {y:.3f} {r.Z-i[8]:.3f}\n angles 0 {i[3]} 0\n}}\n'); x+=i[7]-i[6]+2.5
        mx=x0+B/2; h=max(2.2,d*.12)
        s=d*.045                                    # korten: 8 st i underkant, d*.36 framför kameran
        zk=r.Z-d*.62
        for n,e in enumerate(kort):
            for v in (0,180):
                rader.append(f'GenericEntity KORT_{g}_{n}_{v} : "{POST}" {{\n components {{\n  MeshObject "{{5872F0EB7FA40561}}" {{\n   Materials {{\n    MaterialAssignClass "{{{gid(f"k{n}")}}}" {{\n     SourceMaterial "Poster_A1_mat"\n     AssignedMaterial "{e}"\n    }}\n   }}\n  }}\n }}\n coords {mx+(n-3.5)*s*.8:.3f} {mark(mx)+s*.75:.3f} {zk+(0.01 if v==0 else -0.01):.3f}\n angles 0 {v} 0\n scale {s:.3f}\n}}\n')
        shots.append((g,(mx,mark(mx)+h,r.Z-d),(0,-.05,1),w))
        zb=r.Z+max(DJUP[g]); zk=zb+d*.62
        for n,e in enumerate(kort):
            rader.append(f'GenericEntity KORTS_{g}_{n} : "{POST}" {{\n components {{\n  MeshObject "{{5872F0EB7FA40561}}" {{\n   Materials {{\n    MaterialAssignClass "{{{gid(f"k{n}")}}}" {{\n     SourceMaterial "Poster_A1_mat"\n     AssignedMaterial "{e}"\n    }}\n   }}\n  }}\n }}\n coords {mx+(3.5-n)*s*.8:.3f} {mark(mx)+s*.75:.3f} {zk:.3f}\n angles 0 0 0\n scale {s:.3f}\n}}\n'); rader.append(rader[-1].replace("KORTS_","KORTT_").replace("angles 0 0 0","angles 0 180 0"))
        shots.append((g+"_s",(mx,mark(mx)+h,zb+d),(0,-.05,-1),w))
        if g=="nara":
            q=lambda i:x0+sum(I[j][7]-I[j][6]+2.5 for j in range(i))+(I[i][7]-I[i][6])/2
            for nm,i,dx,dz,hh in (("nk1",0,-3.4,5.5,1.9),("nk2",0,0,4.2,1.6),("nm1",2,-7,8,2),("nm2",2,2.5,5.5,1.7),("ns",3,-9,10,2.2)):
                zz=r.Z+I[i][10]; shots.append((nm,(q(i)+dx,mark(q(i))+hh,zz+dz),(-dx*.8,-.4,-dz),w))
        x0+=B+9
    stang()
    r.write(r.TMP/"kal_shots.txt","".join("%s|%s|%s|{%s}Worlds/SO_Kal_%d.ent\n"%(n," ".join(f"{q:.3f}" for q in p)," ".join(map(str,d)),gid(f"SO_Kal_{w}"),w) for n,p,d,w in shots))
    print(len(shots),"bilder",len(varld),"världar"); print(*[f"{n} avstånd {r.Z-p[2]:.0f} värld {w}" for n,p,d,w in shots],sep="\n")
POST="{335D3C121AF1A613}Prefabs/Props/Commercial/Posters/PosterSingle_A1.et"
def bilder():
    A=[]
    for n in ("Vagg","Allman"):
        t=r.KOPIA/f"Assets/Structures/Commercial/Nordic/Slitage/Data/SO_Slitage_{n}_BCR.tif"
        if not t.with_suffix(".edds").exists(): A+=["--texture",t]
    if A: r.run([r.PY,r.KIT/"import_asset.py","--project",r.KOPIA]+A+["--work",r.TMP/"imp","--session",r.SESSION,"--timeout","600"])
    r.run([r.PY,r.KIT/"capture.py","--project",r.KOPIA,"--shots",r.TMP/"kal_shots.txt","--out-dir",UTM,"--work",r.TMP/"cap","--session",r.SESSION,"--timeout","600","--settle","12","--settle-next","3"])
def rensa():
    import shutil
    shutil.rmtree(r.KOPIA/"Assets/SO_Kal",ignore_errors=True)
    for p in (r.KOPIA/"Worlds").glob("SO_Kal_*"): shutil.rmtree(p) if p.is_dir() else p.unlink()
if __name__=="__main__":
    bygg()
    if sys.argv[1]=="torr": raise SystemExit
    while not r.min_tur(): time.sleep(3)
    print("MIN TUR",time.strftime("%H:%M:%S"),flush=True)
    try:
        with wb.WorkbenchLock(r.WBQ/"wb.lock",r.SESSION): bilder()
    finally:
        q=r.WBQ/"queue.txt"; raw=q.read_bytes().splitlines(keepends=True)
        q.write_bytes(b"".join(l for l in raw if l.split(b"|")[0].strip()!=r.SESSION.encode())); print("WB KLAR",time.strftime("%H:%M:%S"),flush=True)
