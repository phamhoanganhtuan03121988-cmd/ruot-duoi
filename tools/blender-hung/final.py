import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from skin import *; from ref import *; from rig import *; import time,json,struct
T0=time.time(); tick=lambda s: print('T',s,round(time.time()-T0,1),flush=True)
SZ=int(os.environ.get('SZ','2048')); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('h.blend')); D=bpy.data.objects; SC=bpy.context.scene; gpu(); SCL=816.
with bpy.data.libraries.load(os.path.abspath('b.blend')) as (a,b): b.objects=['shirt','pants','props','body']
for o in b.objects: SC.collection.objects.link(o)
with bpy.data.libraries.load(os.path.abspath('hair.blend')) as (a,b): b.objects=['hair']
for o in b.objects: SC.collection.objects.link(o)
D['body'].vertex_groups.clear(); bpy.context.view_layer.update()
TS=np.ones(3); TB=np.zeros(3); TO=np.zeros(3); TWf=lambda p:(np.asarray(p,float)-TB)*TS+TO
def only_(ns): # chỉ hiện các vật này khi nướng bóng
    for o in D:
        if o.type=='MESH': o.hide_render=o.name not in ns
WT={}
for n in ('shirt','pants','props','body','hair'):
    o=D[n]; P=co(o); W=np.zeros((len(P),len(BN))); G0={g.index:bi[g.name] for g in o.vertex_groups if g.name in bi}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in G0: W[v.index,G0[g.group]]=g.weight
    f=W.sum(1)<.01; W[f]=bw(P[f]) if f.any() else W[f]; WT[n]=W/W.sum(1)[:,None]; print('NOW',n,int(f.sum()))
_q=WT['props']; z=TWf(co(D['head']))[:,2]; W=np.zeros((len(z),len(BN))); k=ss(1.45,1.51,z); W[:,bi['head']]=k; W[:,bi['chest']]=1-k; WT['head']=W
for n in ('shirt','pants','body','props'): pack(D[n],.0015 if n=='props' else .003,True)
pack(D['head']); tick('uv'); A3=lambda c:np.array(srgb(c)); os.makedirs('out',exist_ok=True)
def save(nm,im,q=88): im.filepath_raw=os.path.abspath(f'out/{nm}.jpg'); im.file_format='JPEG'; SC.render.image_settings.quality=q; im.save()
def fin(o,n,c,h,rough,k=.10,sss=0,sz=SZ): im=toimg(n+'_c',np.clip(c,0,1)); nm=toimg(n+'_n',nmap(h,sz,k),False); o.data.materials.clear(); o.data.materials.append(texmat(n,im,rough,nm,sss,0)); save(n+'_c',im); save(n+'_n',nm,86); tick(n)
MZ_=np.array(SC['MZ'],float); SKB=np.array([.57,.262,.132]); SK=SKB; T0_=np.array(SC['EY']).reshape(2,3).mean(0); CR=.30
def headtex(o,S): # da sạch theo khối mặt (mm quanh tâm hai mắt); không dán bóng đổ của ảnh
    P=bake(o,S,'pos'); N=bake(o,S,'nrm'); W_=(P-T0_)*1000/1.08; x,y,z=W_[...,0],W_[...,1],W_[...,2]; ax=abs(x); fr=ss(-.05,.35,-N[...,1])*ss(45,30,y); sk=SKB
    c=np.ones(P.shape)*sk; c*=(1+.022*fbm(P,40)+.014*ns(P,600))[...,None]; rd=lambda q,k,t=(1.04,.72,.60): mixc(q,sk*np.array(t),k)
    c=rd(c,.42*np.exp(-((ax-38)/16.)**2-((z+27)/12.)**2)*fr); c=rd(c,.26*np.exp(-(x/12.)**2-((z+34)/8.)**2)*fr); c=rd(c,.42*ss(64,72,ax)*(z<14)*(z>-50)); c=mixc(c,sk*np.array([1.05,1.07,1.09]),.28*np.exp(-(x/30.)**2-((z-40)/20.)**2)*fr); c*=(1-.20*ss(-94,-106,z)*(y>-15))[...,None]
    rg=np.random.default_rng(7); fk=np.zeros(x.shape) # tàn nhang nhẹ
    for _ in range(40): cx=rg.choice([-1,1])*rg.uniform(19,48); cz=rg.normal(-27,8); rr=rg.uniform(.45,.9); fk=np.maximum(fk,rg.uniform(.2,.5)*np.exp(-((x-cx)**2+(z-cz)**2)/rr**2)*fr)
    c=mixc(c,sk*np.array([.72,.50,.40]),fk*.75)
    li=bake(o,S,'@lidd'); a,b,k=li[...,0],li[...,1],li[...,2]; c=mixc(c,sk*np.array([.88,.68,.58]),.40*k*ss(.55,.30,a)*ss(.02,.08,a)); c=mixc(c,sk*np.array([.50,.28,.20]),.60*k*np.exp(-((a-CR)/.045)**2)); c=rd(c,.30*k*ss(.0,.03,b)*ss(.30,.05,b),(.92,.72,.62)); c=mixc(c,sk*np.array([.70,.42,.34]),.6*k*(a<.012)*(b<.02))
    tb=(ax-12)/41.; bz=np.interp(tb,[0,.3,.65,.85,1.],[12.5,16.5,21.8,21.6,18.8]); bh=np.interp(tb,[-.05,.05,.3,.7,1.,1.05],[.6,3.0,3.4,2.4,.7,.1]); sl=ns(np.stack([(x*.45+np.sign(x)*-z*.55)*.9,x*0,x*0],-1),1.3); m=ss(1.12,.62,abs(z-bz)/bh+.12*sl)*ss(-.05,.08,tb)*ss(1.04,.92,tb)*fr; c=mixc(c,'#140d0b',m*.93)
    # chân râu
    mz=np.interp(ax,[0,1.5,8.5,17,25,30.5,34],[-46,-46.2,-46.6,-48.8,-54.2,-56.2,-54.6]); c=mixc(c,'#1a1210',.80*ss(3.4,1.6,abs(z-mz))*ss(34,28,ax)*ss(.4,1.6,ax)*(y<20)); c=mixc(c,'#1a1210',.80*ss(1.15,.75,np.hypot(ax/14.5,(z+84)/10.))*(y<12)); c=mixc(c,sk*np.array([.62,.60,.62]),.20*ss(-38,-56,z)*ss(-112,-95,z)*ss(62,40,ax)*(y<55)*(.75+.25*ns(P,900)))
    # môi
    ce=np.interp(x,np.linspace(-21,21,len(MZ_)),MZ_)+np.maximum(0,ax-21)*.45; hu=np.interp(ax,[0,2.5,7,13,19,24],[4.3,4.9,4.6,3.4,1.5,.2]); hl=np.interp(ax,[0,7,13,19,24],[7.4,7.0,5.2,2.4,.2]); lm=ss(-.6,.7,z-ce+hl)*ss(-.6,.7,ce+hu-z)*ss(24.6,22.6,ax)*(y<4); lc=A3('#a3584a'); sh=np.where(z>ce,.80,1.0)+.08*np.exp(-((z-ce+4.2)/1.9)**2)*ss(15,5,ax); c=c*(1-.85*lm[...,None])+lc*(sh*(1+.05*ns(P*[1,.2,.2],900)))[...,None]*.85*lm[...,None]
    c=mixc(c,'#5a2417',.75*np.exp(-((z-ce)/.55)**2)*ss(24.4,21.5,ax)*(y<4))
    an=np.arctan2(x,-(y-68)); hh=np.interp(abs(an),[0,.5,.9,1.15,1.35,1.6,1.9,2.3,3.15],[66,64,48,22,-6,18,6,-40,-60]); c=mixc(c,'#15100e',.95*ss(-3,8,z-hh)*(ax<70))
    sa=bake(o,S,'@sac')[...,0]; ao=bake(o,S,'ao',.03,32)[...,:1]; ao=np.where((sa>.02)[...,None],1,ao); c=c*(.72+.28*ao); nos=z>-44
    c=mixc(c,sk*np.array([.30,.14,.10]),.85*ss(.10,.55,-N[...,2])*np.exp(-((ax-7.6)/3.6)**4)*ss(-48,-45,z)*ss(-31,-35,z)*(y<0))
    c=mixc(c,np.where(nos[...,None],sk*np.array([.26,.12,.09]),sk*np.array([.72,.36,.32])),ss(.0,.10,sa)); c=mixc(c,'#4a1712',ss(.12,.34,sa)); c=mixc(c,'#1c0605',ss(.40,.85,sa)); return c,nmap(.5*ns(P,520)+.5*ns(P,230),S,.035)
e_=SC['EY']; EY_=[np.array(e_[:3]),np.array(e_[3:])]; ER_=float(SC['ER'])
only_(['head']); c,n=headtex(D['head'],SZ); im=toimg('head_c',c); nm=toimg('head_n',n,False); D['head'].data.materials.clear(); D['head'].data.materials.append(texmat('head',im,.52,nm,.12)); save('head_c',im,90); save('head_n',nm,84); im=toimg('eye_c',eyetex(512,'#24130b','#5e3a20',.56)); save('eye_c',im,92); em=texmat('eye',im,.08)
for k in 'RL': D['eye'+k].data.materials.clear(); D['eye'+k].data.materials.append(em)
tick('head')
# ===== vải, da, phụ kiện =====
only_(['shirt','pants','props','body']); GOC=A3('#bb8332')
def linen(P,c,amt,f=620): # vải lanh: sợi dọc ngang, đốm sợi sáng
    w1=ns(P*[1,1,.05],f*1.3); w2=ns(P*[.05,.05,1],f*1.3,9); w=.5*w1+.5*w2; sl=ss(.42,.75,ns(P*[1,1,.03],f*.8,3))+ss(.42,.75,ns(P*[.03,.03,1],f*.8,4)); return c*(1+amt*w+.12*fbm(P,14,3))[...,None]+c*(.22*np.clip(sl,0,1))[...,None],w
def kinds(kd): K=np.round(kd[...,0]); bad=abs(kd[...,0]-K)>.02; return K,bad
if not os.environ.get('HO'): # HO=1: chỉ làm lại đầu và tóc
    exec(open('paint.py',encoding='utf8').read())
# tóc
H,Wd=512,256; yy,xx=np.mgrid[0:H,0:Wd]; st=ns(np.stack([xx/Wd*26.,yy/H*1.6,xx*0.],-1),1)*.55+ns(np.stack([xx/Wd*64.,yy/H*2.4,xx*0.+5],-1),1)*.45; c=np.ones((H,Wd,3))*A3('#2a2322')*(1+.6*st)[...,None]; c=mixc(c,'#75656a',.42*ss(.15,.9,st)); cr=np.ones((H,Wd,3))*A3('#8f1e1a')*(1+.75*st)[...,None]; cr=mixc(cr,'#d9564a',.42*ss(.15,.9,st)); cr=mixc(cr,'#3d0a0a',.5*ss(-.1,-.8,st)); c=np.concatenate([c,cr],1); im=toimg('hair_c',c); save('hair_c',im,88)
n=np.stack([-(np.roll(st,-1,1)-np.roll(st,1,1))*1.0,st*0,st*0+1],-1); n/=np.linalg.norm(n,axis=2)[...,None]; n=np.concatenate([n,n],1); nm=toimg('hair_n',n*.5+.5,False); save('hair_n',nm,86)
cc=np.empty(len(D['hair'].data.vertices)*4,np.float32); D['hair'].data.color_attributes['col'].data.foreach_get('color',cc); tn=cc.reshape(-1,4)[:,0]; tn=tn/np.median(tn); TONE=np.clip(.55+.45*tn,.45,1.2)
hd0=co(D['head']); setco(D['head'],TWf(hd0)); D['head'].update_tag(); bpy.context.view_layer.update()
o=D['hair']; uvl=o.data.uv_layers.new(name='UVMap'); nl=len(o.data.loops); lv=np.empty(nl,np.int32); o.data.loops.foreach_get('vertex_index',lv); kd_=np.empty(len(o.data.vertices)*4,np.float32); o.data.color_attributes['kd'].data.foreach_get('color',kd_); kd_=kd_.reshape(-1,4); uv=np.stack([kd_[lv,2],kd_[lv,1]/.18],1); f=np.arange(nl).reshape(-1,4); wrap=(uv[f][...,0].max(1)-uv[f][...,0].min(1))>.5; uv[f[wrap],0]=np.where(uv[f[wrap],0]<.3,uv[f[wrap],0]+1,uv[f[wrap],0]); uv[:,0]=.02+uv[:,0]*.40+.5*(kd_[lv,3]>.5); uvl.data.foreach_set('uv',uv.astype(np.float32).ravel()); o.data.materials.clear(); o.data.materials.append(texmat('hair',bpy.data.images['hair_c'],.42,nm))
hb=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get()); hd=BVHTree.FromObject(D['head'],bpy.context.evaluated_depsgraph_get()); q=co(o); N=np.empty(len(q)*3,np.float32); o.data.vertex_normals.foreach_get('vector',N); N=N.reshape(-1,3); rnd=np.random.default_rng(1).normal(size=(14,3)); rnd/=np.linalg.norm(rnd,axis=1)[:,None]; AO=np.zeros(len(q))
for i in range(len(q)):
    c0=0
    for d in rnd:
        d=d if d@N[i]>0 else -d; p=Vector(q[i]+N[i]*.0012)
        if hb.ray_cast(p,Vector(d),.04)[0] or hd.ray_cast(p,Vector(d),.04)[0]: c0+=1
    AO[i]=1-c0/14
AO=(.45+.75*AO)*np.where(kd_[:,3]>-1,1,1)*TONE; tick('hair')
# ---- xuất ----
parts=[]; blob=b''
def exp(n,o,W,C=None):
    global blob
    me=o.data; me.calc_loop_triangles(); nl=len(me.loops); lv=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',lv); uv=np.empty(nl*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); q=co(o)
    if o.parent is None: q=q+np.array(o.location)
    HD=n in('head','lid','teeth','eye'); q=TWf(q) if HD else q
    nr=np.empty(len(q)*3,np.float32); me.vertex_normals.foreach_get('vector',nr); nr=nr.reshape(-1,3); nr=nr/TS if HD else nr; nr=nr/np.maximum(np.linalg.norm(nr,axis=1),1e-9)[:,None]; key=np.concatenate([lv[:,None],np.round(uv*16384).astype(np.int64)],1); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); vi=lv[fi]; T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',T); I=inv[T].astype(np.uint32)
    # sắp xếp đỉnh theo thứ tự dùng
    _,fu=np.unique(I,return_index=True); order=I[np.sort(fu)]; mp=np.empty(len(fi),np.int64); mp[order]=np.arange(len(order)); I=mp[I].astype(np.uint32); vi=vi[order]; U=uv[fi][order]; g=lambda a:np.stack([-a[:,0],a[:,2],a[:,1]],1); P_=g(q[vi]).astype(np.float32); N_=np.round(np.clip(g(nr[vi]),-1,1)*127).astype(np.int8); w=W[vi]; ix=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,ix,1); ww/=np.maximum(ww.sum(1),1e-9)[:,None]; ww=np.round(ww*255); ww[:,0]+=255-ww.sum(1); c_=np.clip((C[vi] if C is not None else np.ones(len(vi)))*200,0,255).astype(np.uint8); n_=len(vi)
    mo=[]
    if n in ('head','lid','teeth','strap'):
        for e in MN:
            if n in('head','lid'): v=np.empty(len(q)*3,np.float32); me.attributes['e_'+e].data.foreach_get('vector',v); v=v.reshape(-1,3)*TS; q2=q+v
            else: v=np.zeros((len(q),3),np.float32); v[nUp[0]:nUp[1]]=JW[e]; v[nUp[1]:]=JW[e]*np.array([1,1,.30 if e=='1' else .85]); q2=q+v
            tr=np.array([t.vertices for t in me.loop_triangles]); fn=np.cross(q2[tr[:,1]]-q2[tr[:,0]],q2[tr[:,2]]-q2[tr[:,0]]); n2=np.zeros_like(q2); fn0=np.cross(q[tr[:,1]]-q[tr[:,0]],q[tr[:,2]]-q[tr[:,0]]); n0=np.zeros_like(q2)
            for c__ in range(3): np.add.at(n2,tr[:,c__],fn); np.add.at(n0,tr[:,c__],fn0)
            nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=1),1e-12)[:,None]; mo.append(np.concatenate([g(v[vi]),g((nz(n2)-nz(n0))[vi])],1).astype(np.float32))
    MO=np.stack(mo,1).tobytes() if mo else b''
    b=P_.tobytes()+U.astype(np.float32).tobytes()+np.concatenate([N_,np.zeros((n_,1),np.int8)],1).tobytes()+ix.astype(np.uint8).tobytes()+ww.astype(np.uint8).tobytes()+np.repeat(c_[:,None],4,1).tobytes()+I.tobytes()+MO; parts.append({'n':n,'v':n_,'i':len(I),'o':len(blob),'m':len(mo)}); blob+=b; print('PART',n,n_,len(I)//3)
def teeth():
    zt=(1465-TV)/816; bm=bmesh.new(); ul=bm.loops.layers.uv.new('uv'); n=64; R=9
    def arch(a,r=1.): return np.array([.0275*r*math.sin(a),TY+.030*(1-math.cos(a))*1.55])
    def strip(z0,z1,up): # hàng răng có khe nhẹ
        V=[]
        for i in range(n+1):
            a=(i/n*2-1)*1.12; g_=abs(((i/n*10.)%1)-.5)*2; bump=.0011*(1-g_**6); q=arch(a); nr_=np.array([math.sin(a),-math.cos(a)]); row=[]
            for j in range(R):
                t_=j/(R-1); z=z0+(z1-z0)*t_; e=(.0010*(g_**8) if j==R-1 else 0)*(1 if up else -1); d=bump*(1-.35*t_**3)-(.0022 if j==R-1 else 0); p=q*(1 if up else .95)+nr_*d+(0 if up else np.array([0,.0060])); row.append(bm.verts.new((p[0],p[1],z+e)))
            V.append(row)
        for i in range(n):
            for j in range(R-1):
                f=bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1])); f.smooth=True
                for lp,(uu,vv) in zip(f.loops,((i/n,j/(R-1)),((i+1)/n,j/(R-1)),((i+1)/n,(j+1)/(R-1)),(i/n,(j+1)/(R-1)))): lp[ul].uv=(.02+.96*uu,(.55+.42*vv) if up else (.05+.42*vv))
    strip(zt+.0095,zt-.0036,True); nu=len(bm.verts); strip(zt-.0145,zt-.0085,False); bm.verts.ensure_lookup_table(); nl_=len(bm.verts)
    # lưỡi
    G_=[]; 
    for i in range(17):
        row=[]
        for j in range(17): a=i/16*2-1; t_=j/16; row.append(bm.verts.new((a*.0150*math.sqrt(max(0.,1-(1-min(1,t_*2.2))**2)*.98+.02),TY+.0260+t_*.030,zt-.0138+.0035*(1-a*a)+.004*t_-.0045*(1-min(1,t_*3))**2)))
        G_.append(row)
    for i in range(16):
        for j in range(16):
            f=bm.faces.new((G_[i][j],G_[i+1][j],G_[i+1][j+1],G_[i][j+1])); f.smooth=True
            for lp in f.loops: lp[ul].uv=(.5,.505)
    bm.normal_update(); me=bpy.data.meshes.new('teeth'); bm.to_mesh(me); o=bpy.data.objects.new('teeth',me); SC_.collection.objects.link(o); return o,(nu,nl_)
def eyelids(): # mí mắt mới: vỏ mịn ôm nhãn cầu, khoét khe mắt theo từng biểu cảm
    n=36; ts=np.linspace(0,1,n+1); S_=[-2,-1,0,.02,.06,.12,.2,.3,.42,.56,.72,.86,1.,1.35]; prof=lambda s:np.interp(s,[0,.06,.2,.42,.7,1],[1.045,1.078,1.10,1.10,1.08,1.03]); ek=['0','1','2','3','4','5','b']; allP={k:[] for k in ek}; F=[]; UVv=[]; base=0
    for si,c in enumerate(EY_):
        sg=(-1,1)[si]; ctr=np.array([c[0]*816,1465-c[2]*816])
        for up in (True,False):
            for k in ek:
                cu,cl=lidcurve(0 if k=='b' else int(k),ts)
                if k=='b': cu=cl+(4*ts*(1-ts))[:,None]*np.array([0,.25])
                E=(cu if up else cl).copy(); E[:,0]*=-1 if sg>0 else 1; q=(E-ctr)/816; q[:,1]*=-1; L=np.linalg.norm(q,axis=1); q*=np.minimum(1,.93*ER_/np.maximum(L,1e-9))[:,None]
                ph=np.pi*(1-ts) if sg>0 else np.pi*ts; ph=np.pi-ph; sx=np.cos(np.pi*ts)*(1 if sg>0 else -1); ring=np.stack([sx,np.sin(np.pi*ts)*(1 if up else -1)],1)*ER_*1.0
                for s in S_:
                    if s==-2: # hàng mi / mép ướt
                        w=(.35+.65*np.sin(np.pi*np.clip(1-ts*.9,0,1))**.5*(1-ts)**.6)*np.sin(np.pi*np.clip(ts*.94+.05,0,1))**.4; ln=(.0021 if up else .0005)*w; y=-np.sqrt(np.maximum((1.045*ER_)**2-(q**2).sum(1),1e-9)); p=np.stack([q[:,0]+sg*ln*(1-ts)*.9,y-ln*.9,q[:,1]-(ln*.35 if up else -ln*.3)*(1 if k!='b' else 1)],1)
                    elif s==-1: y=-np.sqrt(np.maximum((.985*ER_)**2-(q**2).sum(1),1e-9)); p=np.stack([q[:,0],y,q[:,1]],1)
                    elif s>1: p=np.stack([ring[:,0]*1.12,ring[:,0]*0+.28*ER_,ring[:,1]*1.12],1)
                    else:
                        z=q+(ring-q)*s; R=ER_*(prof(s)+(.012 if k=='b' and up else 0)); y=-np.sqrt(np.maximum(R*R-(z**2).sum(1),1e-9)); p=np.stack([z[:,0],y,z[:,1]],1)
                    allP[k].append(p+c)
            vv={-2:.03,-1:.10}; m=n+1
            for s in S_:
                vy=vv.get(s,.16+.80*min(1,max(s,0))**.6)
                if up and s>=0:
                    for t_ in ts: lw=2. if .02<t_<.12 else .52-.24*t_; UVv.append((.25,.16+.13*s/lw if s<lw else .29+.67*min(1,(s-lw)/max(1-lw,.05))**.7))
                else: UVv+= [((.25 if up else .75),vy)]*m
            o_=lambda r,i:base+r*m+i
            for i in range(n):
                F.append((o_(2,i),o_(2,i+1),o_(0,i+1),o_(0,i))); F.append((o_(1,i),o_(1,i+1),o_(2,i+1),o_(2,i)))
                for r in range(2,len(S_)-1): F.append((o_(r,i),o_(r,i+1),o_(r+1,i+1),o_(r+1,i)))
            base+=len(S_)*m
    A={k:np.concatenate(v) for k,v in allP.items()}; me=bpy.data.meshes.new('lid'); me.from_pydata(A['0'].tolist(),[],F); me.update()
    bm=bmesh.new(); bm.from_mesh(me)
    for f in bm.faces:
        f.smooth=True; c=f.calc_center_median(); e_=min(EY_,key=lambda q:abs(q[0]-c.x))
        if f.normal.dot(c-Vector(e_))<0: f.normal_flip()
    bm.to_mesh(me); bm.free(); ul=me.uv_layers.new(name='uv')
    for l in me.loops: ul.data[l.index].uv=UVv[l.vertex_index]
    for k in ek[1:]: a_=me.attributes.new('e_'+k,'FLOAT_VECTOR','POINT'); a_.data.foreach_set('vector',(A[k]-A['0']).astype(np.float32).ravel())
    o=bpy.data.objects.new('lid',me); SC_.collection.objects.link(o)
    # bỏ mí cũ trên da mặt
    H=D['head']; bm=bmesh.new(); bm.from_mesh(H.data); wu,wl_=lidcurve(2,ts); wn=lidcurve(0,ts)[1]
    def inop(c): # nằm trong khe mắt lúc mở to nhất
        u=-abs(c.x)*816; v=1465-c.z*816; return wu[0,0]+.3<u<wu[-1,0]-.2 and np.interp(u,wu[:,0],wu[:,1])+.4<v<max(np.interp(u,wl_[:,0],wl_[:,1]),np.interp(u,wn[:,0],wn[:,1]))-.2
    dl=[f for f in bm.faces if any(f.calc_center_median().y<e_[1]+.1*ER_ and ((f.calc_center_median()-Vector(e_)).length<ER_*1.035 or ((f.calc_center_median()-Vector(e_)).length<ER_*1.12 and inop(f.calc_center_median())) or all((v.co-Vector(e_)).length<ER_*1.058 for v in f.verts)) for e_ in EY_)]; print('MIDcut',len(dl)); bmesh.ops.delete(bm,geom=dl,context='FACES_ONLY'); bm.to_mesh(H.data); bm.free(); return o
setco(D['head'],hd0); D['head'].update_tag(); bpy.context.view_layer.update()
hbv=BVHTree.FromObject(D['head'],bpy.context.evaluated_depsgraph_get()); ZMW=T0_[2]+1.08*float(np.median(MZ_[5:9]))/1000; TV=1465-ZMW*816; q_=[hbv.ray_cast(Vector((0,-.5,ZMW+t)),Vector((0,1,0)),.6)[0].y for t in (.0085,.006,-.007,-.0095)]; TY=float(np.mean(q_))+.0085; print('MIDty',q_,TY)
SC_=bpy.context.scene; TE,nUp=teeth(); LD=D['lid']
hw=np.zeros(len(BN)); hw[bi['head']]=1; MN=['1','2','3','4','5','b']; JW={}
q_=co(D['head']); jm=(abs(q_[:,0])<.012)&(q_[:,1]<-.085)&(abs(q_[:,2]-(T0_[2]-.095))<.007); print('MIDjm',jm.sum())
for e in MN: v=np.empty(len(q_)*3,np.float32); D['head'].data.attributes['e_'+e].data.foreach_get('vector',v); d_=v.reshape(-1,3)[jm].mean(0); JW[e]=np.array([0,max(0,-d_[2])*.42,min(0,d_[2])*.78]); print('MIDjaw',e,d_)
for n in ('body','shirt','pants','props','head'): exp(n,D[n],WT[n])
exp('hair',D['hair'],WT['hair'],AO)
for i,k in enumerate('RL'): w_=np.zeros(len(BN)); w_[bi['eye'+k]]=1; exp('eye',D['eye'+k],np.tile(w_,(len(D['eye'+k].data.vertices),1)))
exp('lid',LD,np.tile(hw,(len(LD.data.vertices),1))); exp('teeth',TE,np.tile(hw,(len(TE.data.vertices),1)))
g=lambda p:[-p[0],p[2],p[1]]
def sweat(): # đường lăn của giọt mồ hôi, đo trên nét mặt mệt
    v=np.empty(len(q_)*3,np.float32); D['head'].data.attributes['e_5'].data.foreach_get('vector',v); H=q_+v.reshape(-1,3); D['head'].data.calc_loop_triangles(); b=BVHTree.FromPolygons(H.tolist(),[tuple(t.vertices) for t in D['head'].data.loop_triangles]); out=[]
    for u,v0,ln,r in ((21,133,6,1.1),(29,139,7,1.35),(25,146,4,1.),(-27,138,8,1.2),(12,137,5,.9),(-14,134,4,.85),(40,184,40,1.2),(-41,180,42,1.3),(-36,200,34,1.),(41,212,28,1.),(33,206,34,.95),(-33,222,24,1.1),(-22,238,14,1.),(20,240,13,.95),(-7,203,3,.7)):
        P=[]
        for i in range(8):
            t=i/7; vv=v0+ln*t; uu=u*(1-.10*t*ln/40)+math.sin(t*5+u)*.5; o=Vector((uu/816*1.08,0,T0_[2]+1.08*(171.4-vv)/816)); d=Vector((-u*.010,1,0)).normalized(); s=o-d*.3; h_=b.ray_cast(s,d,.6)
            if h_[0] is None: continue
            P.append(g([round(float(x),5) for x in TWf(np.array(h_[0]))])+g([round(x,3) for x in h_[1]]))
        if len(P)>4: out.append({'p':P,'r':r*.0021})
    print('MIDsweat',len(out)); return out
LC=SK*np.array([1.,.96,.93]); print('MIDlc',LC)
hd_=json.dumps({'lid':[float(z) for z in LC],'parts':parts,'bones':BN,'joints':{**{n:g([float(t) for t in J[n]]) for n in J},'eyeR':g(TWf(EY_[0]).tolist()),'eyeL':g(TWf(EY_[1]).tolist())},'sweat':sweat(),'morphs':['happy','surprise','angry','worry','tired','blink']}).encode(); hd_+=b' '*(-len(hd_)%4); open('out/hung.bin','wb').write(struct.pack('<I',len(hd_))+hd_+blob); tick('export')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('final.blend'))
