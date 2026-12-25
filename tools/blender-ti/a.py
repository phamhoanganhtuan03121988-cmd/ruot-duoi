import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from ref import *
fresh(); obs=body(['GEO-body_male_stylized']); B=obs[0]; B.name='body'; B.location=(0,0,0)
if B.animation_data: B.animation_data_clear()
for m in list(B.modifiers): B.modifiers.remove(m)
n=len(B.data.vertices); a=co(B); fs=np.empty(len(B.data.polygons),np.int32); B.data.attributes['.sculpt_face_set'].data.foreach_get('value',fs)
vfs={}; 
def vset(k): return np.array(sorted({v for p in B.data.polygons if fs[p.index]==k for v in p.vertices}))
ear=vset(29); x,y,z=a[:,0].copy(),a[:,1].copy(),a[:,2].copy(); sg=np.sign(x); ax=abs(x); front=ss(-.09,-.125,y)
# mũi gọn, sống thẳng
w=G(z-1.588,.030)*ss(.052,.030,ax)*ss(-.118,-.135,y); a[:,0]*=1-.27*w; a[:,1]+=w*(-.128-y)*.12; a[:,2]+=.005*w
w=G(z-1.625,.026)*ss(.022,.008,ax)*front; a[:,1]-=.0035*w
# môi mỏng, cười
zm=1.5452; w=G(z-zm,.020)*ss(.056,.036,ax)*front; a[:,2]+=(zm-z)*.30*w; w=G(z-zm+.002,.034)*G(ax,.040)*front; a[:,1]+=.0045*w
k=ss(.008,.036,ax)*G(z-zm,.020)*ss(.066,.044,ax)*front; a[:,2]+=.0078*k; a[:,0]+=sg*.0035*k; a[:,1]+=.0030*k
w=G(ax-.052,.018)*G(z-1.585,.022)*front; a[:,1]-=.0035*w; a[:,2]+=.003*w # má cười
# hàm thon, cằm gọn
w=ss(1.575,1.50,z)*ss(.02,-.05,y)*ss(1.44,1.475,z); a[:,0]*=1-.10*w
w=G(z-1.495,.018)*G(ax,.030)*front; a[:,1]+=.002*w
# mắt: nhướng đuôi mắt
w=G(ax-.062,.016)*G(z-1.628,.016)*front; a[:,2]+=.0028*w
w=G(z-1.672,.014)*ss(.075,.02,ax)*front; a[:,1]+=.0025*w
# tai nhỏ, ép sát
e=a[ear]; c=np.stack([np.sign(e[:,0])*.090,np.full(len(ear),-.004),np.full(len(ear),1.612)],1); t=ss(.086,.100,abs(e[:,0]))[:,None]; a[ear]=e+((c+(e-c)*np.array([.80,.96,.96]))-e)*t
# vòm sọ tròn hơn
w=ss(1.70,1.80,z); a[:,2]+=.005*G(np.hypot(x,y+.02),.09)*w
# đầu to kiểu hoạt hình
HS=HSC; pv=PV; O0=np.stack([x,y,z],1); w=ss(1.440,1.520,z)*(ax<.2); s=(1+(HS-1)*w)[:,None]; a=pv+(a-pv)*np.where(z[:,None]>1.4,s,1)
# vai gọn, eo thiếu niên

fz=vset; fing=np.concatenate([vset(k) for k in (272,273,274,275,276,277,278,279,280,281,282,283,286)]); q=a[fing]; sx=np.sign(q[:,0]); X=abs(q[:,0]); zk=.822; s_=np.maximum(0,zk-q[:,2]); x0=.424-.12*s_-.10*np.maximum(0,-.02-q[:,1]); d_=X-x0; rho=.085; th=np.minimum(s_/rho,3.6); s2=np.maximum(0,s_-3.6*rho); Xn=.424-rho+(rho+d_*.95)*np.cos(th)+s2*np.sin(th); Zn=zk-(rho+d_*.95)*np.sin(th)*1.25+s2*np.cos(th); m_=s_>0; q[m_,0]=(sx*Xn)[m_]; q[m_,2]=Zn[m_]; a[fing]=q

# ---- mắt hẹp lại theo ảnh, mi ôm nhãn cầu ----
a[:,0]*=1-.055*ss(1.46,1.50,a[:,2])*(abs(a[:,0])<.2)
R0=.0385; ES=.74; CE=[]
for s in (-1,1):
    c=pv+(np.array([s*.0407*.945,-.0843,1.630])-pv)*HS; r=R0*HS; d=a-c; l=np.sqrt((d[:,0]/1.2)**2+d[:,2]**2+(d[:,1]*.5)**2); w=(ss(.060*HS*1.25,.030*HS,l)*(O0[:,1]<-.02))[:,None]; c1=c+[0,-r*(1-ES)*.80,0]
    q=c1+d*np.array([ES,ES,ES]); dz=q[:,2]-c1[2]; q[:,2]=c1[2]+dz*.53; rr=np.hypot(q[:,0]-c1[0],q[:,2]-c1[2]); r0=np.hypot(q[:,0]-c1[0],dz); Rn=r*ES; on=(q[:,1]<c1[1]-.2*Rn)&(r0<Rn*1.15); f=lambda t:np.sqrt(np.maximum(Rn*Rn-t*t,(.3*Rn)**2)); q[:,1]-=np.where(on,f(rr)-f(r0),0); a+=(q-a)*w; CE.append(c1)
# ---- khớp mốc khuôn mặt với ảnh ----
px=lambda u,v:np.array([u/SC,(G0-v)/SC]); fr_=O0[:,1]<-.05
def near(x_,z_): d=np.hypot(O0[:,0]-x_,O0[:,2]-z_); q=np.where(fr_&(d<.010),O0[:,1]+d*2.5,9); return int(np.argmin(q))
def sil(z_): q=np.where((abs(O0[:,2]-z_)<.007)&(O0[:,1]<-.045)&(O0[:,0]>0),O0[:,0],-9); return int(np.argmax(q))
LM=[(near(0,1.5452),(0,220)),(near(0,1.558),(0,214)),(near(0,1.528),(0,231)),(near(0,1.575),(0,205)),(near(0,1.63),(0,171)),(near(0,1.476),(0,259)),(near(0,1.72),(0,121))]
for i,(u,v) in ((near(.040,1.546),(25,217)),(sil(1.545),(47.5,220)),(sil(1.63),(51,172)),(sil(1.52),(43,232)),(sil(1.503),(35,244)),(sil(1.69),(50,140)),(near(.04,1.664),(27,157))): LM+=[(i,(u,v)),(near(-O0[i,0],O0[i,2]) if u in (25,27) else int(np.argmin(abs(O0-O0[i]*[-1,1,1]).sum(1))),(-u,v))]
for s in (-1,1): LM.append((None,(s*25.2,171.4),(s*.0407,-.0843,1.630)))
S_=[];T_=[]
for l in LM: S_.append((a[l[0]][[0,2]] if l[0] is not None else CE[0 if l[1][0]<0 else 1][[0,2]])); T_.append(px(*l[1]))
S_=np.array(S_);T_=np.array(T_); dT=T_-S_; print('LM lệch mm',np.round(np.hypot(*dT.T)*1000,1)); ph=lambda r:np.exp(-(r/.026)**2); K_=ph(np.linalg.norm(S_[:,None]-S_[None],axis=2))+np.eye(len(S_))*.05; C_=np.linalg.solve(K_,dT)
def rbf(q): return ph(np.linalg.norm(q[:,None]-S_[None],axis=2))@C_
w=(ss(.02,-.03,a[:,1])*ss(1.44,1.475,a[:,2]))[:,None]; D_=rbf(a[:,[0,2]])*w; a[:,0]+=D_[:,0]; a[:,2]+=D_[:,1]
eyD=[rbf(c[[0,2]][None])[0] for c in CE]
ed_=np.empty(len(B.data.edges)*2,np.int64); B.data.edges.foreach_get('vertices',ed_); ed_=ed_.reshape(-1,2); dg_=np.bincount(ed_.ravel(),minlength=n)
# ---- đường nghiêng và bề ngang mặt theo tỉ lệ người thật ----
a=body_fn(a)
setco(B,a); 
def H(p): p=np.array(p,float); return tuple(pv+(p-pv)*HS)
exec(open('head.py',encoding='utf8').read())
bpy.context.scene['EY']=[v for e in EY for v in e]; bpy.context.scene['ER']=ER; bpy.context.scene['HS']=HS
smooth(B)
for i,e in enumerate(EY):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=ER,location=e); o=bpy.context.object; o.name='eye'+'RL'[i]; smooth(o)
    q=co(o); uv=o.data.uv_layers[0].data
    for l in o.data.loops: v=q[l.vertex_index]; uv[l.index].uv=(.5+(v[0])/ER*.48,.5+v[2]/ER*.48) if v[1]<0 else (.02,.02)
bpy.context.view_layer.update()
# tách đầu / tay chân; phần thân bị áo quần che thì bỏ khi xuất
B.data.materials.clear(); full=B.copy(); full.data=B.data.copy(); full.name='full'; bpy.context.scene.collection.objects.link(full); full.hide_render=True
gpu(); stage()
head=HB; head.name='head'; bm=bmesh.new(); bm.from_mesh(head.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<1.392 or (abs(f.calc_center_median().x)>.072 and f.calc_center_median().z<1.47) or (f.calc_center_median().z<1.45 and f.calc_center_median().y>.070)],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(head.data); bm.free(); pack(head)
bm=bmesh.new(); bm.from_mesh(B.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z>=1.415 and abs(f.calc_center_median().x)<.105 or f.calc_center_median().z>1.5],context='FACES'); bm.to_mesh(B.data); bm.free()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('a.blend'))
