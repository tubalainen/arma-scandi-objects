"""Renderar bild 2 (snett framifrån) och bild 3 (snett bakifrån) till katalogen, för objekt som saknar bilder.

    pip install bpy pillow
    python3 tools/katalog/rendera.py [namn eller regex utan SO_ ...] [--om] [--vaxter mapp]

Gör inga bilder av objekt vars modell inte finns i repot (spelets egna hus, affischer med flera):
lägg foton i bilder/<Namn>_2.jpg och _3.jpg för hand. bilder/<Namn>_1.jpg ersätter Game Master-bilden.
--vaxter: mapp med spelets växttexturer som RGBA-png (begonia, echium, tagetes, pelargonia, calluna,
klover, rollika, gras, nat, vass, avenbok). Utan den hoppas blommande objekt över. De ligger inte i repot: de tillhör Bohemia."""
import argparse,bpy,sys,re,os,glob,math,tempfile
from PIL import Image
from mathutils import Matrix,Vector,Euler
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
M=os.path.join(H,'..','..','mod','SkandinaviskaObjekt','');BILDER=H+'/bilder/';VX=None;SAKN=set()
EM={os.path.basename(p)[:-5]:p for p in glob.glob(M+'Assets/**/*.emat',recursive=True)}
C=Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))   # Enfusion (x,y upp,z fram) <-> Blender (x,z,y)
def ematlas(n):
    p=EM.get(n)
    if not p: return None
    t=open(p,encoding='utf-8').read(); d={'cls':t.split()[0]}
    if re.match(r'\w+ : "\{',t): d['arv']=re.match(r'\w+ : "\{\w+\}([^"]+)',t)[1]
    for k,v in re.findall(r'^ (\w+) (.+)$',t,re.M): d[k]=v.strip().rstrip('{').strip()
    ut=re.search(r'UVTransform(?:_1)? MatUVTransform[^{]*(?:"\{\w+\}")?\s*\{(.*?)\}',t,re.S)
    d['til']=(1,1)
    if ut:
        a=re.search(r'TilingU ([\d.]+)',ut[1]);b=re.search(r'TilingV ([\d.]+)',ut[1]);d['til']=(float(a[1]) if a else 1,float(b[1]) if b else 1)
    return d
def tif(v):
    m=re.search(r'\{\w+\}([^"]+)',v or '')
    if not m: return None
    p=M+m[1].replace('.edds','.tif')
    return p if os.path.exists(p) else None
def pick(d,*ks):
    for k in ks:
        if k in d: return d[k]
def satt(mat,namn):
    d=ematlas(namn)
    mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial');b=nt.nodes.new('ShaderNodeBsdfPrincipled');nt.links.new(b.outputs[0],o.inputs[0])
    b.inputs['Roughness'].default_value=.6
    if not d: b.inputs['Base Color'].default_value=(.5,.5,.5,1);SAKN.add(namn);return
    vx=re.match(r'SO_Miljo_Vx(Begonia|Echium|Tagetes|Pelargon|Ljung|Klover|Rollika|Sedum|Gras|Nat|Vass|Avenbok|AvenTorr)',namn)
    if vx and VX:
        col=[float(x) for x in d.get('Color','1 1 1 1').split()][:3]
        p=VX+'/'+dict(Begonia='begonia',Echium='echium',Tagetes='tagetes',Pelargon='pelargonia',Ljung='calluna',Klover='klover',Rollika='rollika',Sedum='rollika',Gras='gras',Nat='nat',Vass='vass',Avenbok='avenbok',AvenTorr='avenbok')[vx[1]]+'.png'
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p,check_existing=True);t.image.alpha_mode='CHANNEL_PACKED'
        mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1
        nt.links.new(t.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*[min(1,c) for c in col],1);nt.links.new(mx.outputs[2],b.inputs['Base Color'])
        g=nt.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.4;nt.links.new(t.outputs[1],g.inputs[0]);nt.links.new(g.outputs[0],b.inputs['Alpha']);return
    if 'arv' in d and not tif(pick(d,'BCRMap','BCR_1')): SAKN.add('ARV '+namn)
    if 'Glass' in d['cls'] or 'Glas' in namn and 'BCRMap' not in d and 'BCR_1' not in d:
        b.inputs['Base Color'].default_value=(.75,.85,.88,1);b.inputs['Alpha'].default_value=.25;b.inputs['Roughness'].default_value=.05;return
    col=[float(x) for x in (pick(d,'Color','Color_1') or '1 1 1 1').split()][:3]
    bcr=tif(pick(d,'BCRMap','BCR_1'));nmo=tif(pick(d,'NMOMap','NMO_1','NTCMap'));op=tif(pick(d,'OpacityMap'))
    if pick(d,'BCRMap','BCR_1') and not bcr:
        SAKN.add(namn+' (spelets textur)'); col=[c*(.55 if max(col)>.6 else 1) for c in col]
    uv=nt.nodes.new('ShaderNodeUVMap');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(*d['til'],1);nt.links.new(uv.outputs[0],mp.inputs[0])
    def tx(p,cs):
        n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(p,check_existing=True);n.image.colorspace_settings.name=cs
        n.image.alpha_mode='CHANNEL_PACKED';nt.links.new(mp.outputs[0],n.inputs[0]);return n
    if bcr:
        t=tx(bcr,'sRGB');mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1
        nt.links.new(t.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*[min(1,c) for c in col],1);nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(*col,1)
    b.inputs['Metallic'].default_value=min(1,float(pick(d,'Metalness','Metalness_1') or 0))*.6 if bcr or nmo else 0
    if op:
        t=tx(op,'Non-Color');s=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(t.outputs[0],s.inputs[0])
        g=nt.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.4;nt.links.new(s.outputs[0],g.inputs[0]);nt.links.new(g.outputs[0],b.inputs['Alpha'])
def poster(o):
    t=open(M+o['e'],encoding='utf-8').read()
    i=t.find('SCR_PreviewEntityComponent');ut=[]
    for bl in re.split(r'SCR_BasePreviewEntry "',t[i:])[1:]:
        g=lambda k,d='': (re.search(k+r' ([^\n]+)',bl) or [0,d])[1]
        me=re.search(r'm_Mesh "\{\w+\}([^"]*)"',bl)
        ut.append(dict(par=int(g('m_iParentID','-1')),mesh=me[1] if me else '',piv=g('m_iPivotID').strip('"'),pos=[float(x) for x in g('m_vPosition','0 0 0').split()],
            ang=[float(x) for x in g('m_vAngles','0 0 0').split()],sk=[float(x) for x in g('m_vScale','1 1 1').split()]))
    return ut
def lokal(p):
    x,y,z=[math.radians(a) for a in p['ang']]
    R=Matrix.Rotation(y,4,'Y')@Matrix.Rotation(x,4,'X')@Matrix.Rotation(z,4,'Z')
    return Matrix.Translation(p['pos'])@R@Matrix.Diagonal((*p['sk'],1))
def byt(o):
    """materialbyten i prefaben"""
    if not o['prefab']: return {}
    t=open(M+o['prefab'],encoding='utf-8').read()
    return {a:b for a,b in re.findall(r'SourceMaterial "([^"]+)"\s+AssignedMaterial "\{\w+\}[^"]*/([^"/]+)\.emat"',t)}
def klipp(objs):
    """tar bort det som ligger under marken (grund och fundament)"""
    import bmesh
    bpy.context.view_layer.update()
    for x in objs:
        x.data=x.data.copy();bm=bmesh.new();bm.from_mesh(x.data);bm.transform(x.matrix_world)
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
        bm.transform(x.matrix_world.inverted());bm.to_mesh(x.data);bm.free()
def scen(o):
    global SAKN;SAKN=set()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    P=poster(o);W=[];saknar=[];objs=[];cache={}
    B=byt(o)
    for i,p in enumerate(P):
        w=lokal(p)
        if p['par']>=0 and p['par']<len(W): w=W[p['par']]@w
        W.append(w)
        if not p['mesh']: continue
        f=M+p['mesh'].replace('.xob','.fbx')
        if not os.path.exists(f) or p['piv']: saknar.append(p['mesh']);continue
        fore=set(bpy.data.objects)
        if f in cache: nya=[(x.copy()) for x in cache[f]];[bpy.context.scene.collection.objects.link(x) for x in nya]
        else:
            bpy.ops.import_scene.fbx(filepath=f)
            nya=[]
            for x in [x for x in bpy.data.objects if x not in fore]:
                n=x.name.split('.')[0]
                if x.type!='MESH' or re.search(r'_LOD[1-9]',n) or re.match(r'(UTM|UCX|UBX|USP|UCS|UCL|OCC|COM|LC)_',n): x.hide_render=True;continue
                nya.append(x)
            cache[f]=nya
        for x in nya:
            if 'mw' not in x: x['mw']=[v for r in x.matrix_world for v in r]
            mw=Matrix([x['mw'][j*4:j*4+4] for j in range(4)])
            x.parent=None;x.matrix_world=C@w@C@mw;objs.append(x)
    if not objs: return None,saknar
    if o.get('mark'): klipp(objs)
    for m in bpy.data.materials:
        k=m.name.split('.')[0];r=re.sub(r'_[0-9A-F]{16}$','',k)
        satt(m,B.get(k) or B.get(r) or r)
    bpy.context.view_layer.update()
    return objs,saknar
def kamera(objs,az,el,rel):
    V=[]
    for x in objs:
        if not x.data.vertices: continue
        me=x.data;st=max(1,len(me.vertices)//4000);mw=x.matrix_world
        V+=[mw@me.vertices[i].co for i in range(0,len(me.vertices),st)]
    lo=Vector([min(v[i] for v in V) for i in range(3)]);hi=Vector([max(v[i] for v in V) for i in range(3)]);mitt=(lo+hi)/2
    d=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))  # från objektet mot kameran; +Y = framsidan
    r=Vector((-math.cos(az),math.sin(az),0));u=r.cross(d)*-1
    if u.z<0:u=-u
    f=2.6;b=.5*.90;h=.375*.90;D=.01
    pr=[((v-mitt).dot(r),(v-mitt).dot(u),(v-mitt).dot(d)) for v in V]
    for _ in range(3):
        D=max(max(abs(x)*f/b+z,abs(y)*f/h+z) for x,y,z in pr)
        xs=[x*f/(D-z) for x,y,z in pr];ys=[y*f/(D-z) for x,y,z in pr]
        cx=(max(xs)+min(xs))/2*D/f;cy=(max(ys)+min(ys))/2*D/f
        mitt=mitt+r*cx+u*cy;pr=[(x-cx,y-cy,z) for x,y,z in pr]
    sc=bpy.context.scene;cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);sc.collection.objects.link(c)
    cd.sensor_width=36;cd.lens=36*f;cd.clip_start=.001;cd.clip_end=5000
    c.location=mitt+d*D;c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();sc.camera=c
    return lo,hi
def ljus(lo,hi):
    sc=bpy.context.scene;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
    s=bpy.data.lights.new('s','SUN');s.energy=2.6;s.angle=.2;so=bpy.data.objects.new('s',s);sc.collection.objects.link(so);SOL.append(so)
    bpy.ops.mesh.primitive_plane_add(size=max((hi-lo).length*60,1),location=((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z-.001));g=bpy.context.object
    g.is_shadow_catcher=True
    sc.render.engine='CYCLES';sc.cycles.samples=14;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.render.film_transparent=True
    sc.render.resolution_x=480;sc.render.resolution_y=360;sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('T','4'))
SOL=[]
def spara(p,ut):
    i=Image.open(p).convert('RGBA');o=Image.new('RGBA',i.size,(236,238,238,255));o.alpha_composite(i)
    o.convert('RGB').resize((400,300),Image.LANCZOS).save(ut,quality=84,optimize=True)
def main():
    global VX
    from bygg_katalog import register,matt,pa_vagg
    a=argparse.ArgumentParser();a.add_argument('namn',nargs='*');a.add_argument('--om',action='store_true');a.add_argument('--vaxter');a=a.parse_args()
    VX=a.vaxter and os.path.abspath(a.vaxter);os.makedirs(BILDER,exist_ok=True)
    mt=matt()
    for o in register():
        n=o['namn']
        if a.namn and not any(re.fullmatch(v,n) for v in a.namn): continue
        if os.path.exists(f'{BILDER}{n}_2.jpg') and not a.om: continue
        m=mt.get(o['prefab']);o['mark']=bool(m) and m[0][1]<-.05 and not pa_vagg(m) and n!='Eka_01'
        SOL.clear();objs,sak=scen(o)
        if not objs or sak or any(m.startswith('ARV') for m in SAKN): print('HOPPAR ÖVER',n,sak[:2],sorted(SAKN)[:2],flush=True);continue
        with tempfile.TemporaryDirectory() as d:
            for nr,az,el in ((2,-32,14),(3,148,20)):
                lo,hi=kamera(objs,math.radians(az),math.radians(el),1)
                if nr==2: ljus(lo,hi)
                SOL[0].rotation_euler=Euler((math.radians(42),0,math.radians(180-az-50)))
                bpy.context.scene.render.filepath=f'{d}/{nr}.png';bpy.ops.render.render(write_still=True);spara(f'{d}/{nr}.png',f'{BILDER}{n}_{nr}.jpg')
        print('KLAR',n,flush=True)
if __name__=='__main__': main()
