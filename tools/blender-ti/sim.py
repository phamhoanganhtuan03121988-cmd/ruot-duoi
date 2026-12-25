import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from ref import *
import time
WHAT=os.environ['WHAT']; bpy.ops.wm.open_mainfile(filepath=os.path.abspath('a.blend')); D=bpy.data.objects; full=D['full']; full.hide_viewport=False; full.hide_render=False
S=Vector(body_fn([.195,.03,1.37])[0]); E=Vector(body_fn([.335,.02,1.14])[0]); ax=(E-S).normalized()
def band(c,ax_,h,rx,ry,th,ph):
    c=np.array(c,float); ax_=np.array(ax_,float); ax_/=np.linalg.norm(ax_); e1=np.cross(ax_,[0,1,0.]); e1/=np.linalg.norm(e1); e2=np.cross(ax_,e1); n=56; pr=[(-1,-.55),(-.98,.2),(-.80,.85),(-.45,1.05),(0,1.0),(.45,1.08),(.80,.85),(.98,.2),(1,-.55)]; V=[];F=[]
    for i in range(n):
        a=i/n*6.28318; w=1+.030*math.sin(a*3+ph)+.018*math.sin(a*7+ph*2); hh=1+.05*math.sin(a*2+ph)
        for (u,t) in pr: V.append(c+ax_*(u*h/2*hh+.0035*math.sin(a*4+ph))+(e1*math.cos(a)*(rx*w+t*th*.5)+e2*math.sin(a)*(ry*w+t*th*.5)))
    k=len(pr)
    for i in range(n):
        for j in range(k-1): F.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1))
    return V,F
def finish(g,bs):
    bm=bmesh.new(); bm.from_mesh(g.data)
    for V,F in bs:
        vs=[bm.verts.new(v) for v in V]; [bm.faces.new([vs[i] for i in f]) for f in F]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(g.data); bm.free(); smooth(g)
    for o in list(D):
        if o is not g: bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(WHAT+'.blend'))
if WHAT=='pants': # dựng ống quần theo đúng đường viền trong ảnh
    A=load('r2.png'); M=fgmask(A); zi=np.linspace(.36,.86,70); T=[]
    for z in zi:
        lim=235 if z<.72 else 165; row=M[int(round(G0-z*SC))]; a1=np.nonzero(row[int(CF):int(CF)+lim])[0]; a2=np.nonzero(row[int(CF)-lim:int(CF)][::-1])[0]; T.append(((a1[0]+a2[0])/2/SC,(a1[-1]+a2[-1])/2/SC))
    k5=lambda v:np.convolve(np.pad(np.array(v),4,'edge'),np.ones(9)/9,'valid'); T=np.array(T); t0,t1=k5(T[:,0]),k5(T[:,1]); print('viền',T[::12].round(3).tolist())
    fc=co(full); zz=np.concatenate([np.linspace(.300,.42,16),np.linspace(.43,.70,28),np.linspace(.708,1.01,30)]); n=56; V=[];tag=[]
    sl=lambda z,c:fc[(abs(fc[:,2]-z)<.016)&c]; prof=[]
    for z in zz: q=sl(z,(fc[:,0]>0)&(fc[:,0]<(.205 if z>.75 else .30))); prof.append((q[:,0].min(),q[:,0].max(),np.percentile(q[:,1],2),np.percentile(q[:,1],98)))
    prof=np.stack([k5(c) for c in np.array(prof).T],1)
    for s in (-1,1):
        for j,z in enumerate(zz):
            x0,x1,y0,y1=prof[j]; i0=float(np.interp(z,zi,t0)); i1=float(np.interp(z,zi,t1)); wc=float(ss(.385,.335,z)); i0=i0*(1-wc)+(.1605-.064)*wc; i1=i1*(1-wc)+(.1605+.064)*wc; wt=float(ss(.86,.94,z)); i1=i1*(1-wt)+(x1+.007)*wt; b=float(ss(.70,.785,z)); i0*=1-b; cx=(i0+i1)/2; hw=(i1-i0)/2; cy=(y0+y1)/2; hd=(y1-y0)/2+.008+.010*float(ss(.95,.80,z)); 
            if z<.74: hd=max(hd,hw*.92)*(1-wc)+.062*wc
            for k in range(n):
                a=k/n*6.28318; c,e=math.cos(a),math.sin(a); X1=cx+hw*c; X2=i1*max(0,c)**.85 if c>0 else 0.; x=X1*(1-b)+X2*b; y=cy+hd*np.sign(e)*abs(e)**(.92); V.append((x,y,z)); tag.append((s,c,e,b))
    V=np.array(V); tag=np.array(tag); nr=np.stack([tag[:,1],tag[:,2],tag[:,1]*0],1); am=ss(.31,.37,V[:,2])*ss(.98,.80,V[:,2])*(1-.8*(tag[:,1]<.1)*tag[:,3]); q=V*np.array([1,1,1]); an=np.arctan2(tag[:,2],tag[:,1])
    f1=ns(np.stack([np.cos(an)*2.2,np.sin(an)*2.2,V[:,2]*3+tag[:,0]*3],1),1); f2=1-abs(ns(np.stack([np.cos(an)*1.6+V[:,2]*5,np.sin(an)*1.6,V[:,2]*13+tag[:,0]*5],1),1))*2; f3=ns(np.stack([np.cos(an)*6,np.sin(an)*6,V[:,2]*4+tag[:,0]],1),1)
    V+=nr*(am*(.007*f1+.0065*f2*ss(.62,.42,V[:,2])+.006*f3*ss(.50,.36,V[:,2])+.0025*f3))[:,None]; V[tag[:,3]>.999,0]=np.maximum(V[tag[:,3]>.999,0],0); V[(tag[:,3]>.999)&(tag[:,1]<=1e-6),0]=0; V[:,0]=np.maximum(V[:,0],0)*tag[:,0]
    F=[]; m=len(zz)
    for s in range(2):
        for j in range(m-1):
            for k in range(n):
                f=[s*m*n+j*n+k,s*m*n+j*n+(k+1)%n,s*m*n+(j+1)*n+(k+1)%n,s*m*n+(j+1)*n+k]
                if all(abs(V[i][0])<1e-7 and tag[i][3]>.999 for i in f): continue
                F.append(f[::-1] if s==0 else f)
    me=bpy.data.meshes.new('pants'); me.from_pydata(V.tolist(),[],F); me.update(); g=bpy.data.objects.new('pants',me); bpy.context.scene.collection.objects.link(g); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if abs(v.co.x)<1e-6],dist=2e-4); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(me); bm.free()
    np.save('pants_q.npy',co(g)); finish(g,[band((s*.1605,cyc,.305),(0,0,1),.058,.066,.062,.020,s+1) for s in (-1,1) for cyc in [float((prof[2][2]+prof[2][3])/2)]]); print('PANTS',len(co(D['pants']))); sys.exit()
g=full.copy(); g.data=full.data.copy(); g.name=WHAT; bpy.context.scene.collection.objects.link(g); bm=bmesh.new(); bm.from_mesh(g.data)
def cut(co,no,f=lambda c:True): # bỏ phía +no
    ge=[x for x in bm.faces if f(x.calc_center_median())]; ed={e for x in ge for e in x.edges}; vs={v for x in ge for v in x.verts}
    bmesh.ops.bisect_plane(bm,geom=ge+list(ed)+list(vs),plane_co=co,plane_no=no,dist=1e-5)
    bmesh.ops.delete(bm,geom=[x for x in bm.faces if f(x.calc_center_median()) and (x.calc_center_median()-Vector(co)).dot(Vector(no))>0],context='FACES')
def rings(sel,n,mv): # kéo dài mép
    es=[e for e in bm.edges if e.is_boundary and sel((e.verts[0].co+e.verts[1].co)/2)]
    for i in range(n):
        r=bmesh.ops.extrude_edge_only(bm,edges=es); vs=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]; es=[e for e in r['geom'] if isinstance(e,bmesh.types.BMEdge)]
        for v in vs: v.co=mv(v.co.copy(),i)
isarm=lambda c: c.z>.93 and (abs(c.x)>float(np.interp(c.z,[.95,1.10,1.25,1.33],[.18,.165,.150,.150])) and c.z<1.33 or abs(c.x)>.19)
if WHAT=='shirt':
    SL=S+ax*.225
    for s in (-1,1): cut((s*SL.x,SL.y,SL.z),(s*ax.x,ax.y,ax.z),lambda c:c.x*s>.165 and c.z>.70)
    cut((0,0,.93),(0,0,-1),lambda c:abs(c.x)<.24); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<.9295],context='FACES'); cut((0,.0,1.452),(0,-.22,1),lambda c:abs(c.x)<.16)
else:
    cut((0,0,1.01),(0,0,1)); cut((0,0,.318),(0,0,-1))
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if abs(f.calc_center_median().x)>(.29 if f.calc_center_median().z>.62 else .40)],context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.normal_update()
W=1.018 # eo
for v,n in [(v,v.normal.copy()) for v in bm.verts]:
    c=v.co; 
    if WHAT=='shirt':
        if isarm(c):
            t=(Vector((abs(c.x),c.y,c.z))-S).dot(ax); o=.014+.012*float(ss(0,.12,t))
        else: o=.011+.020*float(np.exp(-((c.z-1.11)/.10)**2)); o*=1-.72*float(np.exp(-((c.z-W)/.022)**2)); o=o*float(ss(1.46,1.40,c.z))+.007*(1-float(ss(1.46,1.40,c.z)))
        v.co=c+n*o
    else:
        z=c.z; k=float(ss(1.0,.84,z)*ss(.33,.46,z)); inn=max(0,-n.x*(1 if c.x>0 else -1)) if z<.84 else 0; o=.007+k*(.040+.022*float(np.exp(-((z-.50)/.1)**2)))*(1-.75*inn); s=1 if c.x>0 else -1; v.co=c+n*o
        if z<.78 and v.co.x*s<.006: v.co.x=.006*s
if WHAT=='shirt':
    rings(lambda c:c.z<.96 and abs(c.x)<.24,5,lambda c,i: Vector((c.x*(1.055),c.y*(1.075),c.z-.0135)))
bm.normal_update(); bm.to_mesh(g.data); bm.free(); g.data.materials.clear()
m=g.modifiers.new('s','SUBSURF'); m.levels=1; m.subdivision_type='CATMULL_CLARK'; m.boundary_smooth='PRESERVE_CORNERS'; only(g); bpy.ops.object.modifier_apply(modifier='s'); print(WHAT,len(g.data.vertices),flush=True)
q=co(g); vg=g.vertex_groups.new(name='pin'); 
if WHAT=='shirt':
    A=np.stack([abs(q[:,0]),q[:,1],q[:,2]],1); t=(A-np.array(S))@np.array(ax); arm=np.array([isarm(Vector(c)) for c in q]); w=np.where(arm,ss(.212,.222,t),np.maximum(np.maximum(ss(.016,.009,abs(q[:,2]-W)),ss(1.438,1.452,q[:,2]+.22*-q[:,1]*0-(-.22)*q[:,1]*-1)),0))
    w=np.maximum(w,np.where(arm,0,ss(.105,.085,np.hypot(q[:,0],q[:,1]-.01))*ss(1.42,1.44,q[:,2])))
else: w=np.maximum(ss(.975,.99,q[:,2]),ss(.338,.328,q[:,2]))
for i in np.nonzero(w>0)[0]: vg.add([int(i)],float(w[i]),'REPLACE')
c=g.modifiers.new('c','CLOTH'); T=c.settings; T.quality=6; T.mass=.18; T.tension_stiffness=T.compression_stiffness=12; T.shear_stiffness=5; T.bending_stiffness=.35 if WHAT=='shirt' else .5; T.tension_damping=T.compression_damping=6; T.bending_damping=.6; T.air_damping=2; T.vertex_group_mass='pin'; T.pin_stiffness=1; T.shrink_min=T.shrink_max=-.07 if WHAT=='shirt' else -.025
c.collision_settings.distance_min=.004; c.collision_settings.collision_quality=3; c.collision_settings.use_self_collision=True; c.collision_settings.self_distance_min=.003; c.point_cache.frame_end=60
only(full); full.modifiers.new('col','COLLISION'); full.collision.thickness_outer=.004; full.collision.cloth_friction=12
if WHAT=='shirt':
    with bpy.data.libraries.load(os.path.abspath('pants.blend')) as (a_,b_): b_.objects=['pants']
    p=b_.objects[0]; bpy.context.scene.collection.objects.link(p); only(p); p.modifiers.new('col','COLLISION'); p.collision.thickness_outer=.004; p.collision.thickness_inner=.02; p.collision.cloth_friction=8
t0=time.time(); N=int(os.environ.get('FR','34'))
for f in range(1,N+1): bpy.context.scene.frame_set(f)
print('SIM',time.time()-t0,flush=True)
dg=bpy.context.evaluated_depsgraph_get(); r=np.empty(len(q)*3,np.float32); g.evaluated_get(dg).data.vertices.foreach_get('co',r); r=r.reshape(-1,3); print('MOVE',abs(r-q).max(),abs(r-q).mean()); np.save(WHAT+'_q.npy',q); g.modifiers.clear(); r=r.astype(np.float64)
setco(g,r)
# gấu xắn: dải cuộn dày
bs=[]
for s in (-1,1): c=S+ax*.232; m=[abs(v[0]-s*c.x)+abs(v[2]-c.z)<.10 for v in r]; q=r[m]; t=(np.stack([abs(q[:,0]),q[:,1],q[:,2]],1)-np.array(S))@np.array(ax); q=q[t>.205]; cc=q.mean(0); rad=np.linalg.norm(q-cc,axis=1).mean(); print('cổ tay áo',cc.round(3),rad.round(3)); bs.append(band((s*(c.x+.0),cc[1],c.z),(s*ax.x,ax.y,ax.z),.066,max(.052,rad*.98),max(.052,rad*.98),.020,s+2))
finish(g,bs)
