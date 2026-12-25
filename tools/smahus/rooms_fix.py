import json, pathlib
p = pathlib.Path(r"tools\smahus\probe.json"); d = json.loads(p.read_text(encoding="utf-8"))
raw = pathlib.Path(r".tmp\smahus\probe_raw.txt").read_text(encoding="utf-8").splitlines()
def kids(name):
    out=[]; on=False
    for l in raw:
        if l.startswith("ROOT "): on = name in l
        elif on and l.startswith(" CHILD"):
            p_=[s.strip() for s in l[6:].split("|")]
            v=lambda s:[float(x) for x in s.split()]
            pos,r,u,f,mn,mx=v(p_[1][4:]),v(p_[2][6:]),v(p_[3][3:]),v(p_[4][4:]),v(p_[5]),v(p_[6])
            pts=[[pos[j]+a*r[j]+b*u[j]+c*f[j] for j in range(3)] for a in (mn[0],mx[0]) for b in (mn[1],mx[1]) for c in (mn[2],mx[2])]
            out.append(([min(q[j] for q in pts) for j in range(3)],[max(q[j] for q in pts) for j in range(3)]))
    return out
# rum satta efter str?larna n?ra golvet (str?lar h?gre upp tr?ffade inredning/bj?lkar i vanilla-modellen)
R = {
 "garage":   dict(name="SO_Garage_Vit", floor=0.009, x0=-2.167, x1=2.17, z0=-3.962, z1=2.94),
 "forrad":   dict(name="SO_Forrad_Falu", floor=0.432, x0=-1.49, x1=1.509, z0=-1.158, z1=0.846),
 "friggebod":dict(name="SO_Friggebod_Falu", floor=0.1, x0=-2.025, x1=1.997, z0=-1.63, z1=1.337),
 "forrad2":  dict(name="SO_Forrad_Liten_Falu", floor=0.026, x0=-1.587, x1=1.726, z0=-0.975, z1=1.07),
 "vedbod":   dict(name="SO_Vedbod_Falu", floor=0.0, x0=-3.2, x1=3.2, z0=-1.75, z1=1.75, back="+z", open=["-z"]),
}
for k, r in R.items():
    ops=[]
    for lo,hi in kids(r["name"]):
        cx,cz=(lo[0]+hi[0])/2,(lo[2]+hi[2])/2
        dist={"-x":abs(cx-r["x0"]),"+x":abs(cx-r["x1"]),"-z":abs(cz-r["z0"]),"+z":abs(cz-r["z1"])}
        w=min(dist,key=dist.get)
        u0,u1=(lo[2],hi[2]) if w in("-x","+x") else (lo[0],hi[0])
        ops.append([w,round(u0,3),round(u1,3),round(lo[1]-r["floor"],3),round(hi[1]-r["floor"],3)])
    r["openings"]=ops; r.setdefault("open",[])
    print(k, ops)
d["rooms"]=R
p.write_text(json.dumps(d,indent=1),encoding="utf-8")
