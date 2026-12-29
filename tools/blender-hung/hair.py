import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from rig import *; import random
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('h.blend')); D=bpy.data.objects; R=random.Random(4); h=D['head']
bpy.context.view_layer.update(); bv=BVHTree.FromObject(h,bpy.context.evaluated_depsgraph_get()); hv=co(h); print('SKULL',hv.min(0).round(3),hv.max(0).round(3))
V=[];F=[];K=[];WT=[]
def lock(P,w,th,N=None,k=7,tone=0,e0=.35,e1=0.,wts=None):
    P=np.array(P); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; n=np.array(N,float); n-=t*(n*t).sum(1)[:,None]; n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; b=np.cross(t,n); m=len(P); q=np.linspace(0,1,m); W=w*np.maximum(np.minimum(e0+(1-e0)*np.sin(np.clip(q/.3,0,1)*1.571),e1+(1-e1)*np.power(np.clip((1-q)/.45,0,1),.7)),.02); H=np.minimum(th,W*.8+.0002); s=len(V)
    for i in range(m):
        for j in range(k): a=j/k*6.283; V.append(P[i]+b[i]*math.cos(a)*W[i]+n[i]*math.sin(a)*H[i]*(1 if math.sin(a)>0 else .5)); K.append((q[i]*np.linalg.norm(P[-1]-P[0])*1.1,j/k,tone)); WT.append(wts[i] if wts is not None else None)
    for i in range(m-1):
        for j in range(k): F.append((s+i*k+j,s+i*k+(j+1)%k,s+(i+1)*k+(j+1)%k,s+(i+1)*k+j))
def sm(P,k):
    P=np.array(P,float)
    for _ in range(k): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    return P
# ===== tóc gáy dài chấm vai, lòi dưới mũ =====
HC=np.array([0,.002,1.668])
def napes(b,z0,L,flip,off,n=14,cl=0):
    P=[];N=[]
    for i in range(n):
        t=i/(n-1); z=z0-L*t; d=np.array([math.sin(b),-math.cos(b),0]); r=bv.ray_cast(Vector(np.array([0,.0,max(z,1.55)])+d*.4),Vector(-d),.4)[0]; r_=min(.102 if abs(d[0])<.6 else .090,np.linalg.norm((np.array(r)-[0,0,max(z,1.55)])[:2]) if r else .08); r_=max(r_,.082 if d[1]>0 else 0); p=np.array([0,0,z])+d*(r_+off+.006*math.sin(t*3.1)+flip*t**2.6)+np.array([cl*t*t,0,0]); P.append(p); N.append(d+[0,0,.05])
    return sm(P,1),N
nb=10
for lay in (0,):
    s0=len(V); A_=np.linspace(1.42,2*np.pi-1.42,60)
    for a in A_:
        for p in napes(a,1.668,.135,.004,-.001,nb)[0]: V.append(p); K.append((.1,.5,-1)); WT.append(None)
    for i in range(59):
        for j in range(nb-1): F.append((s0+i*nb+j,s0+(i+1)*nb+j,s0+(i+1)*nb+j+1,s0+i*nb+j+1))
for i in range(150): a=1.42+(2*np.pi-2.84)*(i+.5)/150+R.uniform(-.03,.03); P,N=napes(a,R.uniform(1.655,1.675),R.uniform(.125,.178),R.uniform(.010,.042),R.uniform(.001,.009),14,R.uniform(-.012,.012)); lock(P,R.uniform(.0050,.0085),R.uniform(.0030,.0046),N,7,R.random(),.6,.05)
for i in range(70): a=R.uniform(1.4,2*np.pi-1.4); P,N=napes(a,1.65,R.uniform(.12,.19),R.uniform(.02,.060),R.uniform(.006,.013),14,R.uniform(-.02,.02)); lock(P,R.uniform(.0014,.0028),.0018,N,5,R.random(),.4,0)
for s_ in (1,-1): # mai và lọn trước tai
    for i in range(22): b=s_*(R.uniform(1.02,1.22)); P,N=napes(b,1.672,R.uniform(.045,.085),R.uniform(-.002,.006),R.uniform(.0005,.0035),10,-s_*R.uniform(0,.004)); lock(P,R.uniform(.0024,.0042),.0020,N,6,R.random(),.6,0)
NBLK=len(V)
# ===== chỏm lông đỏ trên mũ =====
def cat(P,t): # đường cong mượt
    x=np.clip(t,0,1)*(len(P)-1); i=min(int(x),len(P)-2); f=x-i; g=lambda j:P[max(0,min(len(P)-1,j))]; return .5*((2*g(i))+(g(i+1)-g(i-1))*f+(2*g(i-1)-5*g(i)+4*g(i+1)-g(i+2))*f*f+(3*g(i)-3*g(i+1)+g(i+2)-g(i-1))*f**3)
qs=np.linspace(0,1,40); CL=np.array([cat(PC,q) for q in qs]); T=np.gradient(CL,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; U=np.array([1.,0,0]); FR=[]
for t in T: U=U-t*(U@t); U/=np.linalg.norm(U); FR.append((U.copy(),np.cross(t,U)))
FR=np.array(FR); rad=lambda q:np.interp(q,[0,.06,.18,.40,.62,.8,.92,1],[.013,.020,.034,.052,.062,.060,.048,.030])
jq=[0,2/7,3/7,4/7,5/7,6/7]
def tw_(q): # trọng số xương đuôi
    w=np.zeros(len(BN)); i=int(np.searchsorted(jq,q,side='right'))-1; 
    if q<.05: w[bi['head']]=1-q/.05
    f=float(ss(-.5,.5,(q-jq[i])/(1/7))) if i>0 else 1; r=1-w.sum()
    if i==0: w[bi['p0']]+=r
    else: w[bi[f'p{i}']]+=r*f; w[bi[f'p{i-1}']]+=r*(1-f)
    return w
def tl(r0,th,q1,ph,n=24,am=1.,flare=0):
    P=[];N=[];Wg=[]
    for i in range(n):
        q=i/(n-1)*q1; c=np.array([np.interp(q,qs,CL[:,k]) for k in range(3)]); e=[np.array([np.interp(q,qs,FR[:,m,k]) for k in range(3)]) for m in (0,1)]; a=th+.55*math.sin(q*3.0+ph*.3)+.25*q; r=rad(q)*(r0+flare*max(0,q-.6)); wv=.0120*am*ss(.12,.5,q)*np.array([math.sin(q*9.5+ph),math.cos(q*8+ph*1.3)]); d=e[0]*math.cos(a)+e[1]*math.sin(a); P.append(c+d*r+e[0]*wv[0]+e[1]*wv[1]); N.append(d+.001); Wg.append(tw_(q))
    return P,N,Wg
for i in range(9): a=i*2.4; P,N,Wg=tl(.42,a,.86+.02*(i%3),0,20,.4); lock(P,.026,.020,N,8,-1,.5,.2,Wg)
for i in range(120): r0=math.sqrt((i+.5)/120)*.55+.45; th=i*2.399963; P,N,Wg=tl(r0,th,R.uniform(.78,1.0)-.10*(r0>.9)*R.random(),R.gauss(0,.8)+th*.5,24); lock(P,R.uniform(.0080,.0140),R.uniform(.0045,.0070),N,7,R.random(),.45,0,Wg)
for i in range(110): th=R.uniform(0,6.28); P,N,Wg=tl(R.uniform(.98,1.12),th,R.uniform(.55,1.0),R.uniform(-2,2),20,1.5,R.uniform(0,.8)); lock(P,R.uniform(.0018,.0045),.0022,N,5,R.random(),.3,0,Wg)
V=np.array(V,float); n=len(V); me=bpy.data.meshes.new('hair'); me.from_pydata(V.tolist(),[],F); me.update(); o=bpy.data.objects.new('hair',me); bpy.context.scene.collection.objects.link(o); k=np.array(K)
col=np.array([srgb('#171012') if t<0 else np.array(srgb('#33272a'))*(.8+.5*t) for t in k[:,2]]); 
for nm,arr in (('col',np.concatenate([col,np.ones((n,1))],1)),('kd',np.concatenate([np.full((n,1),9.),k[:,:2],(np.arange(n)>=NBLK)[:,None]*1.],1))): c=me.color_attributes.new(nm,'FLOAT_COLOR','POINT'); c.data.foreach_set('color',arr.astype(np.float32).ravel())
W=np.zeros((n,len(BN))); W[:,bi['head']]=1
for i,w in enumerate(WT):
    if w is not None: W[i]=w
for j in np.nonzero(W.sum(0)>0)[0]:
    g=o.vertex_groups.new(name=BN[j])
    for i in np.nonzero(W[:,j]>1e-4)[0]: g.add([int(i)],float(W[i,j]),'REPLACE')
smooth(o); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); print('HAIR',n,len(F)*2)
for q in list(D):
    if q is not o: bpy.data.objects.remove(q)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('hair.blend'))
