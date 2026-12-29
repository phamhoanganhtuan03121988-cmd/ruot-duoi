# mí mắt, biểu cảm, viền mắt, khoang miệng; lưu h.blend
exec(open('lmk.py',encoding='utf8').read())
mm=lambda p:np.stack([np.asarray(p)[...,0]/.816,-(np.asarray(p)[...,1]-171.4)/.816],-1) # điểm ảnh -> mm (x,z)
bv=BVHTree.FromPolygons(h.tolist(),PL); FR=lambda x,z:(lambda r:np.array(r) if r is not None else None)(bv.ray_cast(Vector((x,-400,z)),Vector((0,1,0)),900)[0])
me=H.data; setco(H,h); me.update(); NV=np.empty(n*3,np.float32); me.vertex_normals.foreach_get('vector',NV); NV=NV.reshape(-1,3).astype(float)
re_=[np.linalg.norm(h-c,axis=1) for c in C]; rmin=np.min(re_,0)
# ---- viền mí: theo góc ngang al, góc cao ph quanh tâm mắt
dirv=lambda al,ph:np.stack([np.sin(al),-np.cos(al)*np.cos(ph),np.cos(al)*np.sin(ph)],-1)
def outs(c,q): # bắn từ nhãn cầu ra ngoài: danh sách khoảng cách tới các lớp da
    o=[];t=R*.93
    for _ in range(3):
        r=bv.ray_cast(Vector(c+q*t),Vector(q),R*1.0+17-t)[0]
        if r is None: break
        t=np.linalg.norm(np.array(r)-c); o.append(t); t+=.02
    return o
def rad(c,al,ph): o=outs(c,dirv(al,ph)); return o[0]+9 if o and o[0]<R+11 else 0
RIM=[]
for c in C:
    sg=np.sign(c[0]); A_=np.radians(np.arange(-84,84.1,1.)); P_=np.radians(np.arange(-50,50.1,1.)); op=np.array([[rad(c,a,p)<R for p in P_] for a in A_]); m0_=len(A_)//2; RN={}
    for st in (1,-1): # đi từ giữa ra hai khoé, mỗi cột giữ đoạn hở liền với cột trước
        pv=None; i=m0_
        while 0<=i<len(A_):
            q=np.nonzero(op[i])[0]; g_=[g for g in np.split(q,np.nonzero(np.diff(q)>1)[0]+1) if len(g)]
            g_=[g for g in g_ if (pv is None and g[0]<=50<=g[-1]) or (pv is not None and min(g[-1],pv[-1])-max(g[0],pv[0])>=0)]
            if not g_ : break
            g=max(g_,key=len); lo_c,hi_c=(g[0],g[-1]) if pv is None else (max(g[0],pv[0]-5),min(g[-1],pv[-1]+5)); g=np.arange(lo_c,hi_c+1)
            if len(g)<3: break
            RN[i]=(g[0],g[-1]); pv=g; i+=st
    k=np.array(sorted(RN)); al=A_[k]; up=np.array([P_[RN[i][1]] for i in k])+.008; lo=np.array([P_[RN[i][0]] for i in k])-.008
    for _ in range(3): up[1:-1]=(up[:-2]+2*up[1:-1]+up[2:])/4; lo[1:-1]=(lo[:-2]+2*lo[1:-1]+lo[2:])/4
    m0,m1=(up[0]+lo[0])/2,(up[-1]+lo[-1])/2; al=np.concatenate([[al[0]-.02],al,[al[-1]+.02]]); up=np.concatenate([[m0],up,[m1]]); lo=np.concatenate([[m0],lo,[m1]]); RIM.append((al,up,lo)); q=[dirv(al[i],up[i])*R for i in (0,len(al)//2,-1)]; print('MIDrim',sg,len(al),np.round(q,1).tolist(),'mở',np.degrees((up-lo).max()).round(1))
def lids_(uf,lf,tilt=0): # uf: mí trên xoay (phần khe mở, + lên), lf: mí dưới (+ lên)
    N=np.zeros_like(h)
    for c,r,(al,up,lo) in zip(C,re_,RIM):
        d=h-c; a=np.arcsin(np.clip(d[:,0]/np.maximum(r,1e-6),-1,1)); p=np.arctan2(d[:,2],-d[:,1]); u=np.interp(a,al,up); l=np.interp(a,al,lo); g=u-l; tt=(a-al[0])/(al[-1]-al[0]); tt=tt if c[0]>0 else 1-tt; mid=(u+l)/2 # tt: 0 khoé trong, 1 đuôi
        k=ss(R*1.75,R*1.25,r)*(d[:,1]<R*.35)*ss(.80,.97,r/R); wu=ss(.62,.03,p-u)*(p>=mid); wl=ss(.55,.03,l-p)*(p<mid); th=g*(uf+tilt*(.5-tt))*wu+g*lf*wl; th=th*k; dx,dy,dz=d.T; cs,sn=np.cos(th),np.sin(th); q=np.stack([dx,dy*cs+dz*sn,dz*cs-dy*sn],1); N+=q-d
    return N
# ---- môi trên / dưới, khoang miệng
import heapq
adj=[[] for _ in range(n)]
for a_,b_ in eh: L_=float(np.linalg.norm(h[a_]-h[b_])); adj[a_].append((b_,L_)); adj[b_].append((a_,L_))
def geo(seeds,lim=999.):
    G_=np.full(n,999.); Q=[(0.,int(i)) for i in seeds]
    for _,i in Q: G_[i]=0
    heapq.heapify(Q)
    while Q:
        d,i=heapq.heappop(Q)
        if d>G_[i] or d>lim: continue
        for j,l in adj[i]:
            if d+l<G_[j]: G_[j]=d+l; heapq.heappush(Q,(d+l,j))
    return G_
near_=lambda p:int(np.argmin(((h-p)**2).sum(1)))
zs=np.arange(-52,-74,-.4); pr=np.array([FR(0,z)[1] for z in zs]); iS=int(np.argmax(np.where((zs<-56)&(zs>-68),pr,-999))); ZM=zs[iS]; iu=int(np.argmin(np.where(zs>ZM,pr,999))); il=int(np.argmin(np.where(zs<ZM,pr,999))); print('MIDmôi khe',ZM,'trên',zs[iu],'dưới',zs[il])
seamz=lambda x:(lambda q:q[np.argmax([FR(x,z)[1] for z in q])])(np.arange(ZM+5,ZM-3,-.4)); SX=np.arange(-21,21.1,3); SZ_=np.array([seamz(x) for x in SX]); sz=lambda x:np.interp(x,SX,SZ_)
gU=geo([near_(FR(x,sz(x)+3.2*(1-(abs(x)/30)**2))) for x in SX]); gL=geo([near_(FR(x,sz(x)-4.2*(1-(abs(x)/30)**2))) for x in SX]); sU=ss(-1.5,1.5,gL-gU)
box=(abs(h[:,0])<50)&(h[:,2]<-14)&(h[:,2]>-112)&(h[:,1]<110); vis=~box; DR=[(-.35,-1,0),(0,-1,0),(.35,-1,0),(-1,-1,0),(1,-1,0),(-1,0,0),(1,0,0),(-1,-1,.6),(1,-1,.6)]; DW=[(0,-1,-1),(0,-.4,-1),(-1,0,-1),(1,0,-1),(0,.3,-1)]
for i in np.nonzero(box)[0]:
    for d in DR+(DW if h[i,2]<-66 or abs(h[i,0])>14 else []):
        d=Vector(d).normalized()
        if bv.ray_cast(Vector(h[i])+d*.5,d,300)[0] is None: vis[i]=True; break
st_=[int(np.argmax(h[:,2]))]; sk_ok=np.zeros(n,bool); sk_ok[st_[0]]=True # chỉ giữ da nối liền với đỉnh đầu; đảo rời bên trong là khoang miệng/mũi
while st_:
    i=st_.pop()
    for j,_l in adj[i]:
        if vis[j] and not sk_ok[j]: sk_ok[j]=True; st_.append(j)
print('MIDdao',(vis&~sk_ok).sum()); vis=sk_ok; sac=geo(np.nonzero(vis)[0]); print('MIDsac',(sac>0).sum(),sac[sac<900].max().round(1))
# ---- hàm dưới xoay quanh khớp thái dương; trọng số nối mượt trên mặt lưới
x_,y_,z_=h.T; low=((sU<.5)&(gL<9)&(abs(x_)<20))|((z_<-74)&(z_>-101)&(y_<8)&(abs(x_)<30)&(sac<1)); top=((sU>.5)&(gU<9)&(abs(x_)<21))|((z_>-44)&(sac<1))|(y_>66)|(z_<-122); wj=np.where(low,1.,np.where(top,0.,.4))
for _ in range(900): wj=np.where(low,1.,np.where(top,0.,avg(wj)))
wj=smf(wj,3,ss(.0,1.,gU+gL-9)); JX=np.array([0,60,-24.])
def jaw(P,a): d=P-JX; th=a*wj; cs,sn=np.cos(th),np.sin(th); return np.stack([P[:,0],JX[1]+d[:,1]*cs-d[:,2]*sn,JX[2]+d[:,2]*cs+d[:,1]*sn],1)
f0=mm(feats(0)); HP=np.array([FR(*p) for p in f0]); HP[9:11,2]=[sz(-21)+.5]*2; print('MIDhp',HP.round(1).tolist())
def gs(idx,dl,s): # trường Gauss đi qua các điểm điều khiển
    Q=HP[idx]; K=np.exp(-((Q[:,None]-Q[None])**2).sum(2)/(2*s*s))+np.eye(len(idx))*.03; return np.exp(-((h[:,None]-Q[None])**2).sum(2)/(2*s*s))@np.linalg.solve(K,dl)
tan=lambda d:d-NV*(d*NV).sum(1)[:,None]
LID={1:(-.10,.20,0),2:(.36,-.06,0),3:(-.08,.06,-.10),4:(.03,.03,.22),5:(-.40,.10,.14)}; EXP={}; fr=(sac<1)
for e in range(1,6):
    f=mm(feats(e)); D2=f-f0; dl=np.zeros((14,3)); dl[:,0]=D2[:,0]; dl[:,2]=D2[:,1]; dl[:6]*=1.05; dl[2:4,2]*={1:1.3,2:1.2,4:.95,5:.9}.get(e,1)
    a,b,vu,vl=inner(e); op=vu is not None; zc=(mm(np.array([[0,(inner(0)[0][1]+inner(0)[1][1])/2]]))[0,1]); ang=0.; du=0.
    if op: up_=mm(np.array([[0,vu]]))[0,1]-zc; dn=zc-mm(np.array([[0,vl]]))[0,1]; ang=max(dn,2.5)/92; du=np.clip(up_,0,6)
    N=jaw(h,ang); d=N-h
    br=tan(gs(range(6),dl[:6],11.))*(ss(R*1.12,R*1.75,rmin)*ss(-6,6,z_)*(y_<50))[:,None]
    co_=dl[[9,10]].copy(); co_[:,2]-=SM[2]*(.6 if e==1 else .9); co_[:,0]-=np.array([-1,1])*SM[0]*.9; co_[:,2]=(co_[:,2]).mean(); co_[:,0]=[-abs(co_[:,0]).mean()*np.sign(-co_[0,0]),abs(co_[:,0]).mean()*np.sign(co_[1,0])]; co_[:,2]+=ang*92*.5*.9 if op else 0; co_[:,1]=np.maximum(0,co_[:,0]*[-1,1])*.55; cn=gs([9,10],co_,10.5); cn*=ss(60,30,y_)[:,None]*ss(R*1.1,R*1.9,rmin)[:,None]
    ul=np.exp(-(x_/15.)**2)*np.exp(-((z_-zs[iu])/9.)**2)*sU*(y_<10); d=d+br+cn; d[:,2]+=ul*du
    if e==1: # má nâng khi cười
        k=np.exp(-((abs(x_)-36)/13.)**2-((z_+30)/12.)**2)*(y_<30); d+=(np.array([0,-3.4,2.6])*k[:,None])*ss(R*1.05,R*1.5,rmin)[:,None]
    d=smf(d,8,ss(R*1.02,R*1.3,rmin)*ss(-1,4,gU+gL-8)); EXP[e]=d+lids_(*LID[e]) if 0 else d+lids_(LID[e][0],LID[e][1],LID[e][2])
EXP['b']=lids_(-.90,.10)
# ---- viền mắt và mi: dải mảnh nằm trên mặt da, bám theo da khi đổi nét mặt
V_=[];F_=[]
def sk_(c,q,off): q=q/np.linalg.norm(q); o=outs(c,q); return c+q*((o[1] if len(o)>1 else o[0] if o else R*1.03)+off)
def skf(p,sg,off,q,s): # chiếu lên da từ phía trước chếch ra ngoài
    d=np.array([-sg*.62,.78,0]); r=bv.ray_cast(Vector(np.array(p)-d*40),Vector(d),80); w=np.array(r[0])-d*off if r[0] is not None else np.array(p); return w
WING=3.2
for c,(al,up,lo) in zip(C,RIM):
    sg=np.sign(c[0]); t=np.linspace(.09,1,61); ai,ao=(al[0],al[-1]) if c[0]>0 else (al[-1],al[0]); base=len(V_); K=11; rows=0; crn=dirv(ao,np.interp(ao,al,up))
    for i,tt in enumerate(t[1:]): # dọc mí trên, từ khoé trong ra đuôi
        a=ai+(ao-ai)*tt; p=np.interp(a,al,up); w=(.45+1.05*tt**1.1)*min(1,(tt-.08)/.16)/R; tk=min(1,(1-tt)/.12+.55)
        for j in range(K): V_.append(sk_(c,dirv(a,p-.012+(w+.075)*(j/(K-1))),.38 if 0<j<K-1 else .02))
        rows+=1
    p1=c+crn*R*1.05; q0=np.array(V_[-K:]); 
    for i in range(0,13): # đuôi viền kéo xếch ra ngoài
        s=i/12; ctr=q0.mean(0)+np.array([sg*WING*s,0,(1.0*s-.6*s*s)]); th=1.0*(1-s)**.9+.05; ctr=ctr+[-sg*.9*(1-s),0,.75*(1-s)]
        for j in range(K): V_.append(skf(ctr+[0,0,th*(2*j/(K-1)-1)],sg,.34 if 0<j<K-1 else .03,q0[j],s))
        rows+=1
    for i in range(rows-1):
        for j in range(K-1): F_.append((base+i*K+j,base+(i+1)*K+j,base+(i+1)*K+j+1,base+i*K+j+1))
    for i in range(0): # sợi mi cong
        tt=.52+.46*i/7; a=ai+(ao-ai)*tt; p=np.interp(a,al,up)+.05; ln=.7+1.1*tt; w=.40; root=sk_(c,dirv(a,p),0); out=dirv(a,p); side=np.array([sg*(tt-.35)*.9,0,0]); s0=len(V_); tx=np.array([1.,0,.0])
        for j in range(4): s=j/3; ctr=root+(out*.9+side)*ln*s+np.array([0,0,1.])*ln*(.25*s+.65*s*s); ww=w*(1-s)**.8+.03; V_+= [ctr-tx*ww,ctr+tx*ww]
        for j in range(3): F_.append((s0+j*2,s0+j*2+1,s0+j*2+3,s0+j*2+2))
# râu: từng sợi mọc trên da, gắn vào da nên cử động theo nét mặt
import random; Rb=random.Random(3)
def hairs(pts,w,lift,k=4): # pts: (x,z,độ nhô) -> sợi 3 cạnh
    P=[]; 
    for x,z,o in pts: r=FR(x,z); r=np.array([x,P[-1][1] if P else -20,z]) if r is None else r; P.append(r+np.array([0,-o,0]))
    P=np.array(P); P[1:,1]=np.minimum(P[1:,1],P[:-1,1]+2.2); m=len(P); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; s0=len(V_)
    for i in range(m):
        q=i/(m-1); b=np.cross(t[i],[0,-1,0]); b/=np.linalg.norm(b)+1e-9; n_=np.cross(b,t[i]); W=w*(.35+.65*math.sin(min(1,q/.35)*1.57))*max(.05,(1-q)**.6)
        for a in (0,2.094,4.189): V_.append(P[i]+b*W*math.sin(a)+n_*W*math.cos(a)*.8)
    for i in range(m-1):
        for j in range(3): F_.append((s0+i*3+j,s0+i*3+(j+1)%3,s0+(i+1)*3+(j+1)%3,s0+(i+1)*3+j))
for sg in (-1,1): # ria mép vểnh
    for i in range(52):
        u0=Rb.random(); v0=Rb.uniform(-1,1); e_=Rb.uniform(.75,1.05); ln=[]
        for j in range(7): q=u0*.55+(1-u0*.55)*e_*j/6; x=np.interp(q,[0,.25,.5,.75,.9,1.],[1.5,8.5,17,25,30.5,34]); z=np.interp(q,[0,.25,.5,.75,.9,1.],[-46.2,-46.6,-48.8,-54.2,-56.2,-54.6])+v0*np.interp(q,[0,.3,.7,1],[1.6,2.6,1.6,.2]); ln.append((sg*x,z,.35+1.3*math.sin(3.1*min(1,j/6+.12))+.5*Rb.random()))
        hairs(ln,Rb.uniform(.45,.75),0)
for i in range(120): # chòm râu cằm
    a=i*2.4; r_=math.sqrt((i+.5)/120); x=13.5*r_*math.cos(a); z=-83+8*r_*math.sin(a); L_=Rb.uniform(11,18)*(1-.35*abs(x)/14); ln=[]
    for j in range(6): q=j/5; ln.append((x*(1-.55*q),max(z-L_*q,-200),.2+2.4*q+1.2*math.sin(q*3)))
    P0=[(a_,b_,c_) for a_,b_,c_ in ln]; hairs(P0,Rb.uniform(.55,.85),0)
for i in range(16): x=Rb.uniform(-4,4); z=Rb.uniform(-69,-72); hairs([(x*(1-.2*j/4),z-1.6*j,.3+.5*math.sin(j/4*3)) for j in range(5)],.5,0)
for sg in (-1,1): # lông mày rậm
    for i in range(64):
        q=i/63+Rb.uniform(-.02,.02); q=min(1,max(0,q)); x=13+40*q; z=np.interp(q,[0,.3,.65,.85,1],[12.5,16.5,21.8,21.6,18.8])+Rb.uniform(-1,1)*np.interp(q,[0,.2,.7,1],[2.3,2.6,1.7,.3]); ln=[]
        for j in range(4): ln.append((sg*(x+Rb.uniform(1.1,1.5)*j*1.3),z+(1.0-1.4*q)*j*.8,.15+.45*math.sin(j/3*3.)))
        hairs(ln,.42,0)
V_=np.array(V_); print('MIDwing',len(V_)); TRI=[]; 
for p in PL: TRI+= [(p[0],p[i],p[i+1]) for i in range(1,len(p)-1)]
TRI=np.array(TRI); ok=(sac[TRI].max(1)<1)&((rmin[TRI].min(1)<R*2.6)|(h[TRI][:,:,2].max(1)<-34)); TRI=TRI[ok]; bt=BVHTree.FromPolygons(h.tolist(),TRI.tolist()); BI=[]
for v in V_:
    r=bt.find_nearest(Vector(v)); t3=TRI[r[2]]; a,b,c_=h[t3]; M_=np.stack([b-a,c_-a],1); uv=np.linalg.lstsq(M_,np.array(r[0])-a,rcond=None)[0]; BI.append((t3,(1-uv.sum(),uv[0],uv[1])))
BT=np.array([b[0] for b in BI]); BW=np.array([b[1] for b in BI]); s0=0
lm=bpy.data.meshes.new('lid'); lm.from_pydata(V_.tolist(),[],F_); lm.update(); LO=bpy.data.objects.new('lid',lm); bpy.context.scene.collection.objects.link(LO); smooth(LO)
ul_=lm.uv_layers.new(name='uv')
for l in lm.loops: ul_.data[l.index].uv=(.25,.05)
# màu quanh mắt: khoảng cách tới mí (để tô nếp mí)
lidd=np.zeros((n,4),np.float32); lidd[:,3]=1
for c,r,(al,up,lo) in zip(C,re_,RIM): d=h-c; a=np.arcsin(np.clip(d[:,0]/np.maximum(r,1e-6),-1,1)); p=np.arctan2(d[:,2],-d[:,1]); m=(r<R*1.9)&(d[:,1]<R*.3); lidd[m,0]=np.clip((p-np.interp(a,al,up)),0,1)[m]; lidd[m,1]=np.clip((np.interp(a,al,lo)-p),0,1)[m]; lidd[m,2]=ss(R*1.9,R*1.3,r)[m]
if os.environ.get('SEE'):
    exec(open(os.environ.get('SEEF','see.py'),encoding='utf8').read())
else:
    # ---- lưu: đổi về hệ toạ độ gốc
    s3=np.ones(3)*1.08/1000
    for k,v in EXP.items():
        a_=me.attributes.new(f'e_{k}','FLOAT_VECTOR','POINT'); a_.data.foreach_set('vector',(v*s3).astype(np.float32).ravel()); print('MIDe',k,np.linalg.norm(v,axis=1).max().round(1),'mm'); a_=lm.attributes.new(f'e_{k}','FLOAT_VECTOR','POINT'); a_.data.foreach_set('vector',((v[BT]*BW[:,:,None]).sum(1)*s3).astype(np.float32).ravel())
    a_=me.attributes.new('sac','FLOAT_COLOR','POINT'); a_.data.foreach_set('color',np.repeat(np.clip(sac/10,0,1)[:,None],4,1).astype(np.float32).ravel()); a_=me.attributes.new('lidd','FLOAT_COLOR','POINT'); a_.data.foreach_set('color',lidd.ravel())
    setco(H,toB(h)); setco(LO,toB(V_)); smooth(H); cx=np.array([0,83,0]); bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); hw=h; dl=[f for f in bm.faces if (lambda q:q.z<1.45 or (math.hypot(q.x,q.y-.012)>.084 and q.z<1.535 and q.y>-.035))(f.calc_center_median())]; bmesh.ops.delete(bm,geom=dl,context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(me); bm.free(); print('MIDn',len(me.vertices))
    for i,c in enumerate(C):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=1); o=bpy.context.object; o.name='eye'+'RL'[i]; q=co(o); smooth(o); uv=o.data.uv_layers[0].data
        for l in o.data.loops: v=q[l.vertex_index]; uv[l.index].uv=(.5+v[0]*.48,.5+v[2]*.48) if v[1]<0 else (.02,.02)
        setco(o,toB(q*R+c))
    CB_=toB(C); bpy.context.scene['EY']=[float(v) for e in CB_ for v in e]; bpy.context.scene['ER']=float(R*1.08/1000); bpy.context.scene['MZ']=[float(v) for v in SZ_]; print('MIDEY',CB_,R); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('h.blend'))
