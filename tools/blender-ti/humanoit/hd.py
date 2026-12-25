# Đầu, tay lấy từ Humanoit (hw/raw.npz) -> lưới nhẹ + ảnh nướng lại. Kết quả: hn/lo.npz + hn/*.jpg
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; import time; T0=time.time(); tick=lambda s:print('MID',s,round(time.time()-T0,1),flush=True)
fresh(); SC=bpy.context.scene; gpu(); R=np.load('../hw/raw.npz'); mn=list(R['mn'])
EYT=np.array([0,-.0640,1.5853]); E0=(R['eyeR_p'].mean(0)+R['eyeL_p'].mean(0))/2
exec(open('warp.py',encoding='utf8').read())
C={'happy':dict(mouthSmileLeft=.85,mouthSmileRight=.85,cheekSquintLeft=.5,cheekSquintRight=.5,eyeSquintLeft=.2,eyeSquintRight=.2,mouthUpperUpLeft=.12,mouthUpperUpRight=.12,mouthLowerDownLeft=.45,mouthLowerDownRight=.45,jawOpen=.03,browOuterUpLeft=.2,browOuterUpRight=.2),
'surprise':dict(browInnerUp=.9,browOuterUpLeft=.9,browOuterUpRight=.9,eyeWideLeft=.8,eyeWideRight=.8,jawOpen=.36,mouthFunnel=.18),
'angry':dict(browDownLeft=.8,browDownRight=.8,noseSneerLeft=.2,noseSneerRight=.2,mouthPressLeft=.35,mouthPressRight=.35,eyeSquintLeft=.35,eyeSquintRight=.35),
'worry':dict(browInnerUp=1.,mouthFrownLeft=.4,mouthFrownRight=.4,mouthStretchLeft=.4,mouthStretchRight=.4,jawOpen=.10,eyeWideLeft=.35,eyeWideRight=.35),
'tired':dict(jawOpen=.30,browInnerUp=.55,eyeBlinkLeft=.28,eyeBlinkRight=.28,mouthLowerDownLeft=.2,mouthLowerDownRight=.2,cheekSquintLeft=.2,cheekSquintRight=.2),
'blink':dict(eyeBlinkLeft=1.,eyeBlinkRight=1.)}
OUT={}
def de(uv,n=2048):
    g=np.full((n,n),-1,np.int32); bad={}
    for i,t in enumerate(uv*n):
        a,b=np.floor(t.min(0)).astype(int),np.ceil(t.max(0)).astype(int); xs,ys=np.meshgrid(np.arange(a[0],b[0]+1),np.arange(a[1],b[1]+1)); q=np.stack([xs,ys],-1)+.5; d=(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(t[1,1]-t[0,1])
        if abs(d)<1e-9: continue
        w1=((q[...,0]-t[0,0])*(t[2,1]-t[0,1])-(t[2,0]-t[0,0])*(q[...,1]-t[0,1]))/d; w2=((t[1,0]-t[0,0])*(q[...,1]-t[0,1])-(q[...,0]-t[0,0])*(t[1,1]-t[0,1]))/d; m=(w1>1e-3)&(w2>1e-3)&(w1+w2<.999)&(xs>=0)&(ys>=0)&(xs<n)&(ys<n)
        X,Y=xs[m],ys[m]; o=g[Y,X]; k=o>=0; bad[i]=int(k.sum()); g[Y,X]=i
    return np.array([i for i,v in bad.items() if v>0],int)
def go_de(o):
    for _ in range(4):
        me=o.data; nl=len(me.loops); uv=np.empty(nl*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,3,2); b=de(uv); print('MID lech de',len(b))
        if len(b)<3: break
        uv[b]+=np.array([2.+_,2.]); me.uv_layers.active.data.foreach_set('uv',uv.ravel()); pack(o,.003,False)
def mk(nm,P,F,uv=None,col=None):
    me=bpy.data.meshes.new(nm); me.from_pydata([],[],[]); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.loops.add(len(F)*3); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F))*3); me.update(calc_edges=True); me.validate()
    if uv is not None: me.uv_layers.new(name='u').data.foreach_set('uv',uv[F.ravel()].astype(np.float32).ravel())
    if col is not None: me.color_attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',col.astype(np.float32).ravel())
    o=bpy.data.objects.new(nm,me); SC.collection.objects.link(o); smooth(o); return o
def sub(F,keep): k=keep[F].all(1); F=F[k]; u,i=np.unique(F,return_inverse=True); return u,i.reshape(-1,3)
def himat(o,col=None,nrm=None,vc=False,flat=None):
    m=bpy.data.materials.new('h'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1
    if col: t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(col),check_existing=True); src=t.outputs[0]
    if vc:
        a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='c'; x=nt.nodes.new('ShaderNodeVectorMath'); x.operation='MULTIPLY'; nt.links.new(src,x.inputs[0]); nt.links.new(a.outputs['Color'],x.inputs[1]); src=x.outputs[0]
    if flat: b.inputs['Base Color'].default_value=(*flat,1)
    else: nt.links.new(src,b.inputs['Base Color'])
    if nrm: t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(nrm)); t.image.colorspace_settings.name='Non-Color'; n=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0],n.inputs['Color']); nt.links.new(n.outputs[0],b.inputs['Normal'])
    o.data.materials.append(m)
def low(nm,P,F,Mo,W,tris,feat=None):
    # gộp đỉnh trùng (theo cả vị trí lẫn biểu cảm để không dính hai môi)
    key=np.round(P*2e6).astype(np.int64); _,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True); b=b.ravel(); F2=b[F]; F2=F2[(F2[:,0]!=F2[:,1])&(F2[:,1]!=F2[:,2])&(F2[:,0]!=F2[:,2])]; P2=P[a]; M2=Mo[:,a]; W2=W[a]
    o=mk(nm,P2,F2); 
    if feat is not None: g=o.vertex_groups.new(name='g'); fw=feat(P2); [g.add([i],float(w),'REPLACE') for i,w in enumerate(fw) if w>.01]
    m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/len(F2)); m.use_symmetry=False
    if feat is not None: m.vertex_group='g'; m.vertex_group_factor=.35; m.invert_vertex_group=True
    only(o); bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.clear(); p=co(o)
    # chuyển biểu cảm: đỉnh gần nhất cùng hướng pháp tuyến
    def nrm(P,F): f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); n=np.zeros_like(P); [np.add.at(n,F[:,c],f) for c in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]
    N2=nrm(P2,F2); me=o.data; nl=np.empty(len(p)*3,np.float32); me.vertex_normals.foreach_get('vector',nl); nl=nl.reshape(-1,3); kd=KDTree(len(P2)); [kd.insert(Vector(q),i) for i,q in enumerate(P2)]; kd.balance(); m_=np.zeros((len(Mo),len(p),3)); w_=np.zeros((len(p),W.shape[1]))
    for i in range(len(p)):
        r=kd.find_n(Vector(p[i]),10); ix=np.array([x[1] for x in r]); d=np.array([x[2] for x in r]); k=1/(d+2e-5)**2*np.clip(N2[ix]@nl[i]+.1,0.001,1)**3; k/=k.sum(); m_[:,i]=np.einsum('k,mkc->mc',k,M2[:,ix]); w_[i]=k@W2[ix]
    bvl=BVHTree.FromPolygons(P2.tolist(),F2.tolist()); er=np.array([bvl.find_nearest(Vector(q))[3] for q in p]); print('MID lech mm',nm,round(er.max()*1000,2)); print('MID',nm,len(F),'->',len(me.polygons),'dinh',len(p)); return o,m_,w_
def bake2(lo,his,size,kind,ext,spp=8):
    im=bpy.data.images.new('b',size,size); im.colorspace_settings.name='sRGB' if kind=='c' else 'Non-Color'; m=bpy.data.materials.new('b'); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t; lo.data.materials.clear(); lo.data.materials.append(m)
    bpy.ops.object.select_all(action='DESELECT'); [h.select_set(True) for h in his]; lo.select_set(True); bpy.context.view_layer.objects.active=lo; SC.cycles.samples=spp; SC.render.bake.use_selected_to_active=True; SC.render.bake.cage_extrusion=ext; SC.render.bake.max_ray_distance=ext*2.2; SC.render.bake.margin=10
    if kind=='c': bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'})
    else: bpy.ops.object.bake(type='NORMAL')
    a=np.empty(size*size*4,np.float32); im.pixels.foreach_get(a); return a.reshape(size,size,4)
def save(nm,a,q=90):
    im=bpy.data.images.new(nm,a.shape[1],a.shape[0]); b=np.ones(a.shape[:2]+(4,),np.float32); b[...,:3]=a[...,:3]; im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(b.ravel()); im.filepath_raw=os.path.abspath(f'hn/{nm}.jpg'); im.file_format='JPEG'; SC.render.image_settings.quality=q; im.save(quality=q)
def out(nm,o,M,W):
    me=o.data; nl=len(me.loops); lv=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',lv); uv=np.empty(nl*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); n=np.empty(len(me.vertices)*3,np.float32); me.vertex_normals.foreach_get('vector',n); OUT.update({nm+'_p':co(o),nm+'_n':n.reshape(-1,3),nm+'_lv':lv,nm+'_uv':uv.reshape(-1,2),nm+'_m':M,nm+'_w':W})
JS=list(R['body_js']); W0=np.zeros((len(R['body_p']),len(JS))); np.put_along_axis(W0,R['body_j'].astype(np.int64),R['body_w'],1); P0=R['body_p'].astype(float); F0=R['body_i'].reshape(-1,3)
w=os.environ.get('W','head,hand,teeth,rest').split(',')
if os.path.exists('hn/lo.npz'): OUT.update(np.load('hn/lo.npz'))
if 'head' in w:
    t_=tr(P0,'body'); hk_=(t_[:,2]>1.386)&((abs(t_[:,0])<.088)|(t_[:,2]>1.435))&(abs(t_[:,0])<.12)&(W0[:,[JS.index(n) for n in JS if 'Arm' in n or 'Shoulder' in n or 'Hand' in n]].sum(1)<.6)
    u,f=sub(F0,hk_); P=t_[u]; n0_=tr(P0); Mo=np.concatenate([mor('body')[:,u],(t_-n0_)[None,u]]); PN=n0_[u]
    T1=t_[u]; _,ia_,iv_=np.unique(np.round(PN*2e6).astype(np.int64),axis=0,return_index=True,return_inverse=True); iv_=iv_.ravel(); fw_=iv_[f]; Q=T1[ia_].copy(); Q0=Q.copy(); nq=len(Q); ed=np.concatenate([fw_[:,[0,1]],fw_[:,[1,2]],fw_[:,[2,0]]]); ed=np.concatenate([ed,ed[:,::-1]]); dg=np.maximum(np.bincount(ed[:,0],minlength=nq),1)[:,None]
    # làm phẳng rãnh mũi - má
    A_=np.array([.0225,-.046]); B_=np.array([.0400,-.084]); ab=B_-A_; pq=np.stack([abs(Q[:,0]),Q[:,2]-ZE],1)-A_; tt=np.clip(pq@ab/(ab@ab),0,1); dd=np.linalg.norm(pq-tt[:,None]*ab,axis=1); wt=(ss(.0125,.004,dd)*(Q[:,1]<-.035)*ss(.0175,.0215,abs(Q[:,0]))*ss(.0085,.0150,np.hypot(abs(Q[:,0])-.0285,Q[:,2]-ZE+.0735)))[:,None]
    for _ in range(110): av=np.stack([np.bincount(ed[:,0],Q[ed[:,1],c],nq) for c in range(3)],1)/dg; Q=Q+.7*wt*(av-Q)
    dl=(Q-Q0)[iv_]; print('MID lech ranh mm',round(np.abs(dl).max()*1000,2)); PN=PN+dl; P=PN; print('MID dau',P.min(0),P.max(0)); face=lambda p:np.maximum(ss(-.02,-.05,p[:,1])*ss(1.485,1.50,p[:,2])*ss(1.625,1.60,p[:,2]),(.0 if 0 else .35)*ss(.066,.071,abs(p[:,0]))*ss(1.52,1.53,p[:,2])*ss(1.61,1.60,p[:,2]))
    o,M,W=low('head',PN,f,Mo,np.ones((len(u),1)),30000,face); tick('giam'); pack(o,.003,True); go_de(o); hi=mk('hi',P,f,R['body_uv'][u]*[1,-1]+[0,1]); himat(hi,'../hw/tx/1.png','../hw/tx/2.png'); br=mk('br',tr(R['brow_p']),R['brow_i'].reshape(-1,3)); himat(br,flat=(.012,.008,.007)); brs=[br]
    for dz in (.0013,-.0010,.0024):
        q=tr(R['brow_p']); q[:,2]+=dz*ss(.052,.030,abs(q[:,0])); q[:,1]-=.0004; b_=mk('br',q,R['brow_i'].reshape(-1,3)); himat(b_,flat=(.012,.008,.007)); brs.append(b_)
    c=bake2(o,[hi],2048,'c',.005,12); c0=c; hi2=bake2(o,[hi],1024,'n',.003,4); save('head_n',hi2,86); tick('nuong'); SC.render.bake.use_selected_to_active=False; pos=bake(o,1024,'pos'); np.save('hn/headpos.npy',pos.astype(np.float32)); np.save('hn/headpos2.npy',bake(o,2048,'pos').astype(np.float32)); z=pos[...,2].repeat(2,0).repeat(2,1); md=np.median(c0[(z>1.44)&(z<1.47)][:,:3],0); 
    SC.render.bake.use_selected_to_active=True; b0=co(o); setco(o,b0+M[5]); setco(hi,P+Mo[5]); c2=bake2(o,[hi],2048,'c',.0010,12); n2=bake2(o,[hi],1024,'n',.0010,4)
    EC_=[tr((R[f'eye{e}_p'].min(0)+R[f'eye{e}_p'].max(0))[None]/2)[0] for e in 'RL']; em=np.zeros(pos.shape[:2])
    for e in EC_: dx,dy,dz=[pos[...,i]-e[i] for i in range(3)]; em=np.maximum(em,ss(.030,.026,np.abs(dx))*ss(.0115,.0095,dz)*ss(-.017,-.013,dz)*(np.abs(dy)<.03))
    em=np.maximum(em,ss(.021,.018,abs(pos[...,0]))*(pos[...,1]<-.065)*ss(1.534,1.537,pos[...,2])*ss(1.572,1.568,pos[...,2])); em=em[...,None]; hi2[...,:3]=hi2[...,:3]*(1-em)+n2[...,:3]*em; save('head_n',hi2,86); em=em.repeat(2,0).repeat(2,1); c0[...,:3]=c0[...,:3]*(1-em)+c2[...,:3]*em; setco(o,b0)
    rd=M[-1]; M=M[:-1]; setco(o,co(o)+rd); k=(ss(1.442,1.430,z)*(z>1))[...,None]; c0[...,:3]=c0[...,:3]*(1-k)+md*k; save('head_c',c0,90); out('head',o,M,W)
if 'hand' in w:
    for s,K in ((1,'Left'),(-1,'Right')):
        ia,ih=JS.index(K+'ForeArm'),JS.index(K+'Hand'); hw_=W0[:,[i for i,n in enumerate(JS) if n.startswith(K+'Hand')]].sum(1); fw=W0[:,ia]; keep=(hw_+fw>.55)
        J=lambda p:np.array(p); Fh=J([s*.333,.023,1.123]); Hh=J([s*.463,-.136,.967]); Ft=J([s*.27532,.020,1.14664]); Ht=J([s*.38932,.004,.9485]); a=Vector(Hh-Fh).normalized(); b=Vector(Ht-Ft).normalized(); Q=np.array(a.rotation_difference(b).to_matrix()); k=np.linalg.norm(Ht-Ft)/np.linalg.norm(Hh-Fh)
        t=(P0-Fh)@np.array(a)/np.linalg.norm(Hh-Fh); keep&=t>-.02; u,f=sub(F0,keep); P=(P0[u]-Fh)@Q.T*k+Ft; W=np.stack([fw[u],hw_[u]],1); W/=W.sum(1)[:,None]; print('MID tay',K,len(f),k,P.min(0),P.max(0))
        o,M,Wl=low('hand'+K,P,f,np.zeros((0,len(u),3)),W,4200); pack(o,.004,True); hi=mk('hh',P,f,R['body_uv'][u]*[1,-1]+[0,1]); himat(hi,'../hw/tx/1.png','../hw/tx/2.png'); c=bake2(o,[hi],512,'c',.003,8); nn=bake2(o,[hi],512,'n',.003,4); SC.render.bake.use_selected_to_active=False; ps=bake(o,512,'pos'); al=(ps-Ft)@np.array(b)/np.linalg.norm(Ht-Ft); md=np.median(c[(al>.4)&(al<.7)][:,:3],0); kk=(ss(1.10,1.0,al))[...,None]; c[...,:3]=c[...,:3]*(1-kk)+(md*.96+.04*c[...,:3])*kk; nn[...,:3]=nn[...,:3]*(1-kk)+np.array([.5,.5,1])*kk; save('hand'+K[0]+'_c',c,90); save('hand'+K[0]+'_n',nn,86); out('hand'+K[0],o,M,Wl)
    tick('tay')
if 'teeth' in w:
    P=tr(R['teeth_p'],'teeth'); f=R['teeth_i'].reshape(-1,3); u,f=sub(f,P[:,1]<P[:,1].max()-.012); P=P[u]; o,M,W=low('teeth',P,f,mor('teeth')[:,u],np.ones((len(u),1)),7000); pack(o,.004,True); hi=mk('ht',P,f,R['teeth_uv'][u]*[1,-1]+[0,1],R['teeth_c'][u] if R['teeth_c'].shape[1]==4 else np.concatenate([R['teeth_c'][u],np.ones((len(u),1))],1)); himat(hi,'../hw/tx/6.png',None,True); save('teeth_c',bake2(o,[hi],1024,'c',.0012,8),90); out('teeth',o,M,W); tick('rang')
np.savez('hn/lo.npz',**OUT)
