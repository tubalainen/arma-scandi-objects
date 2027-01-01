import bpy,sys,os,json,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; root,part,n,out=a[0],int(a[1]),int(a[2]),a[3]
fs=[os.path.join(d,x) for d,_,f in os.walk(root) for x in f if x.endswith('.fbx')]
fs=sorted(fs,key=os.path.getsize,reverse=True)[part::n]; D={}
for f in fs:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); rel=os.path.relpath(f,root).replace('\\','/')
    for o in bpy.data.objects:            # alla LOD-nivåer
        if o.type!='MESH' or not o.data.uv_layers: continue
        me=o.data; me.calc_loop_triangles(); nt=len(me.loop_triangles)
        if not nt: continue
        li=np.empty(nt*3,int); me.loop_triangles.foreach_get('loops',li); mi=np.empty(nt,int); me.loop_triangles.foreach_get('material_index',mi)
        for k,l in enumerate(me.uv_layers[:2]):
            U=np.empty(len(me.loops)*2,'f4'); l.data.foreach_get('uv',U); U=U.reshape(-1,2)[li].reshape(-1,3,2)
            for s in np.unique(mi):
                m=me.materials[s].name if s<len(me.materials) and me.materials[s] else '-'
                u=np.unique(U[mi==s].round(6),axis=0); D.setdefault(f'{rel}|{m}|{k}',[]).append(u)
np.savez(out,**{k.replace('/','\\'):np.concatenate(v) for k,v in D.items()})
