"""python lager.py <xob> <slot-delnamn>  -> vilka masklager som styr vilka ytor (UV2 + MaskMap), och UV1-täthet"""
import sys, struct, re, json, numpy as np
sys.path[:0]=["../../tools/nyahus"]
import vanilj as V, spelmat
from PIL import Image
X=V.X; K={}
org=V.uvkarta
def uv(s,q,P,F,VV,W,R):
    hb,mm=K["hb"]+bytes(64),K["ms"][K["i"]]; n=F.size; a_,c_=(np.frombuffer(s,"<u2",n,q-12*VV-4*n+2*n*z).astype(int) for z in (0,1))
    G=(c_ if VV==W else a_).reshape(-1,3); a=np.frombuffer(s,"<i2",4*W,q+4*VV).reshape(-1,4)/32767; R=struct.unpack_from("<9f",hb,mm.start()+36)
    hal=lambda k:(np.array([R[k+1]-R[k],R[k+3]-R[k+2]])/2,np.array([R[k]+R[k+1],R[k+2]+R[k+3]])/2); h,m=hal(0); h2,m2=hal(5)
    K.setdefault("u2",[]).append((a[:,2:]*h2+m2)[G]); return (a[:,:2]*h+m)[G].astype("f4")
xob,sl=sys.argv[1:3]
import tempfile,pathlib
V.uvkarta=uv; V.MESH=pathlib.Path("mesh_l"); 
class It(list): pass
d=V.data(xob); c=dict(V.chunks(d)); hb=c["HEAD"].split(b"LZO4")[1]; ms=list(X.DEL.finditer(hb)); K.update(hb=hb,ms=ms,i=0)
_o=uv
def uv_(*a): r=_o(*a); return r
src=V.struct.unpack_from
def rakna(*a):
    r=uv(*a); K["i"]+=1; return r
V.uvkarta=rakna; f=V.MESH/(pathlib.Path(xob).stem+"_"+V.hashlib.md5(xob.lower().encode()).hexdigest()[:6]+".npz"); f.unlink(missing_ok=True); f=V.mesh(xob)
n=np.load(f); P,F,M,U1=n["P"],n["F"],n["M"],n["UV"]; U2=np.concatenate(K["u2"]); mats=json.loads(str(n["mats"])); print("saknade",n["miss"])
for i,(slot,e) in enumerate(mats):
    if not re.search(sl,slot): continue
    q=M==i; T=P[F[q]]; nv=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); A=np.linalg.norm(nv,axis=1)/2; nv/=np.maximum(2*A,1e-12)[:,None]; c_=T.mean(1)
    u=U1[q]; D=np.abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,1,1]-u[:,0,1])*(u[:,2,0]-u[:,0,0]))/2; ok=np.isfinite(D)&(A>.02); print("==",slot,e.split("/")[-1],"area %.0f"%A.sum(),"uv1/m %.2f"%np.sqrt(np.nanmedian(D[ok]/A[ok])))
    t=spelmat.falt(e.split("}")[-1])[1]; mk=t.get("MaskMap"); 
    if not mk: continue
    im=np.asarray(Image.open(spelmat.edds(re.search(r'\}([^"]+)"',mk)[1],2048)).convert("RGB"))/255.; w=U2[q]; S=0
    for b in ((1/3,)*3,(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)):
        p=np.einsum("fkc,k->fc",w,np.array(b)); p=np.nan_to_num(p)%1; S=S+im[(p[:,1]*im.shape[0]).astype(int)%im.shape[0],(p[:,0]*im.shape[1]).astype(int)%im.shape[1]]
    S/=4; print("   uv2 min/max",np.nanmin(w,(0,1)).round(2),np.nanmax(w,(0,1)).round(2)); L=np.where(S[:,2]>.5,4,np.where(S[:,1]>.5,3,np.where(S[:,0]>.5,2,1)))
    for l in (1,2,3,4):
        for rn,r in (("upp",nv[:,1]>.6),("ner",nv[:,1]<-.6),("vagg",abs(nv[:,1])<=.6)):
            z=(L==l)&r
            if A[z].sum()<.3: continue
            h=c_[z,1]; o=np.argsort(h); cs=np.cumsum(A[z][o]); g=[h[o][np.searchsorted(cs,cs[-1]*k)] for k in (.02,.25,.5,.75,.98)]
            print("   lager",l,rn,"%.1f m2"%A[z].sum(),"y",np.round(g,2),"x",c_[z,0].min().round(1),c_[z,0].max().round(1),"z",c_[z,2].min().round(1),c_[z,2].max().round(1))
