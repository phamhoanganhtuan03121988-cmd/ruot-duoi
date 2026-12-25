import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from rig import *; import random
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('h.blend')); D=bpy.data.objects; R=random.Random(4); h=D['head']
TW=Matrix.Translation((0,-.018,1.50))@Matrix.Diagonal((1.10,1,.95,1))@Matrix.Translation((0,0,-(1465-171.4)/816)); setco(h,np.array([TW@Vector(v) for v in co(h)])); h.update_tag(); bpy.context.view_layer.update(); bv=BVHTree.FromObject(h,bpy.context.evaluated_depsgraph_get()); hv=co(h); print('SKULL',hv.min(0).round(3),hv.max(0).round(3))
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
C=np.array([0,-.004,1.528]); RD=np.array([.107,.106,.106]); BN0=PC[0]
def dist(d):
    d=d/np.linalg.norm(d); e=1/np.linalg.norm(d/(RD*np.array([1,1.02 if d[1]>0 else 1.0,1]))); r=bv.ray_cast(Vector(C+d*.4),Vector(-d),.4)[0]; s=np.linalg.norm(np.array(r)-C) if r else 0
    if r and abs(r.x)>.079: s=min(s,.079/max(abs(d[0]),1e-3))
    return e,s,d
HL=([0,.10,.35,.55,.75,.95,1.3,1.6,1.85,2.05,2.5,3.15],[1.560,1.564,1.563,1.549,1.529,1.512,1.504,1.524,1.500,1.462,1.434,1.426])
def hp(a): # điểm chân tóc
    z=np.interp(abs(a),*HL); d=np.array([math.sin(a),-math.cos(a),0]); r=bv.ray_cast(Vector((0,-.004,z))+Vector(d)*.4,-Vector(d),.4)[0]; p=np.array(r) if r else np.array([0,-.004,z])+d*.08
    if abs(p[0])>.079: p=np.array([0,-.004,z])+d*(.079/abs(d[0]))
    return p
d1=BN0-C; d1/=np.linalg.norm(d1)
def path(a,jit=0,lay=0,n=15,sg=1.):
    p0=hp(a); d0=p0-C; d0/=np.linalg.norm(d0); s=1 if a>0 else -1; fr=sg*float(ss(1.15,.25,abs(a))); P=[];N=[]; l0=np.linalg.norm(p0-C)
    for i in range(n):
        t=i/(n-1); d=d0*(1-t)+d1*t; g=math.sin(math.pi*t**.75); d=d+np.array([s*(.62*fr)*g,-.10*fr*g,-.20*fr*g])+np.array([jit*g*.25,0,0]); e,sk,d=dist(d); L=max(e,sk+.0125); k=float(ss(0,.22,t)); r=(l0+.0015)*(1-k)+(L+lay)*k; q=float(ss(.80,1,t)); p=C+d*r; rt=BN0+.024*(d-d1*(d@d1))/(np.linalg.norm(d-d1*(d@d1))+1e-6); P.append(p*(1-q)+rt*q); N.append(d)
    return sm(P,2),N
# lớp nền tối
nb=16
for sg_,A_ in ((0,np.linspace(-np.pi,np.pi,81)),(1,np.linspace(.03,1.2,24)),(1,np.linspace(-1.2,-.03,24))):
    s0=len(V)
    for a in A_:
        for j,p in enumerate(path(a,0,-.0055,nb,sg_)[0]): V.append(p); K.append((j*.01,.5,-1)); WT.append(None)
    for i in range(len(A_)-1):
        for j in range(nb-1): F.append((s0+i*nb+j,s0+(i+1)*nb+j,s0+(i+1)*nb+j+1,s0+i*nb+j+1))
for i in range(14): a=(.012+.022*(i//2))*(-1)**i; P,N=path(a,0,R.uniform(.0,.003),16,.02+.05*(i//2)); lock(P,R.uniform(.0075,.0095),.0042,N,8,R.random(),.5,.55)
for i in range(84): a=(R.uniform(.02,.9)**1.25)*(-1)**i; P,N=path(a,R.uniform(-.2,.2),R.uniform(-.001,.003),16,R.choice((0,.08,.18,.3,.45,.6,.8,1.))); lock(P,R.uniform(.0085,.0120),R.uniform(.0038,.0055),N,8,R.random(),.45,.55)
n1=92
for i in range(n1): a=(i+.5)/n1*2*np.pi-np.pi+R.uniform(-.02,.02); P,N=path(a,R.uniform(-.4,.4),R.uniform(-.001,.0035)); lock(P,R.uniform(.0088,.0125),R.uniform(.0040,.0062),N,8,R.random(),.45,.55)
for i in range(84): a=R.uniform(-np.pi,np.pi); P,N=path(a,R.uniform(-.7,.7),R.uniform(.003,.0065),15,R.random()); lock(P,R.uniform(.0028,.0055),.0028,N,6,R.random(),.25,.5)
for i in range(44): a=R.uniform(-1.4,1.4); P,N=path(a,R.uniform(-.8,.8),R.uniform(.004,.009),15,R.random()); lock(P,.0013,.0011,N,4,R.random(),.2,.5)
# ===== đuôi ngựa =====
def cat(P,t): # đường cong mượt
    x=np.clip(t,0,1)*(len(P)-1); i=min(int(x),len(P)-2); f=x-i; g=lambda j:P[max(0,min(len(P)-1,j))]; return .5*((2*g(i))+(g(i+1)-g(i-1))*f+(2*g(i-1)-5*g(i)+4*g(i+1)-g(i+2))*f*f+(3*g(i)-3*g(i+1)+g(i+2)-g(i-1))*f**3)
qs=np.linspace(0,1,40); CL=np.array([cat(PC,q) for q in qs]); T=np.gradient(CL,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; U=np.array([1.,0,0]); FR=[]
for t in T: U=U-t*(U@t); U/=np.linalg.norm(U); FR.append((U.copy(),np.cross(t,U)))
FR=np.array(FR); rad=lambda q:np.interp(q,[0,.08,.22,.42,.62,.8,.92,1],[.019,.034,.052,.066,.071,.062,.046,.026])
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
for i in range(100): r0=math.sqrt((i+.5)/100)*.55+.45; th=i*2.399963; P,N,Wg=tl(r0,th,R.uniform(.78,1.0)-.10*(r0>.9)*R.random(),R.gauss(0,.8)+th*.5,24); lock(P,R.uniform(.0110,.0185),R.uniform(.0055,.0085),N,7,R.random(),.45,0,Wg)
for i in range(70): th=R.uniform(0,6.28); P,N,Wg=tl(R.uniform(.98,1.12),th,R.uniform(.55,1.0),R.uniform(-2,2),20,1.5,R.uniform(0,.8)); lock(P,R.uniform(.0018,.0045),.0022,N,5,R.random(),.3,0,Wg)
# ===== lọn mai thả hai bên mặt (điểm ảnh phóng 4x) =====
wx=lambda X:(X-604.8)/5768; wz=lambda Y:1.5-(Y-528)/5768
LS=[([(560,95,-.112),(400,190,-.112),(300,360,-.104),(215,560,-.092),(120,740,-.082),(50,900,-.074),(75,1040,-.070),(115,1130,-.068)],.0060),([(570,90,-.112),(430,170,-.114),(330,330,-.108),(255,520,-.097),(170,690,-.086),(90,820,-.078),(45,940,-.072)],.0048),([(520,95,-.108),(330,210,-.106),(230,400,-.094),(160,600,-.082),(150,800,-.074),(215,960,-.070),(270,1080,-.068)],.0044),([(580,90,-.112),(450,150,-.115),(360,290,-.112),(300,430,-.104),(230,560,-.094)],.0040),
([(650,95,-.112),(800,180,-.112),(890,350,-.105),(985,560,-.092),(1030,740,-.080),(1040,880,-.074),(985,1000,-.071),(905,1095,-.070)],.0062),([(660,90,-.112),(830,200,-.110),(950,400,-.098),(1010,620,-.084),(1050,830,-.074),(1100,980,-.068),(1095,1100,-.066),(1045,1200,-.064)],.0052),([(640,90,-.112),(770,160,-.115),(850,300,-.112),(905,420,-.103),(985,540,-.092)],.0040),([(700,110,-.108),(900,230,-.102),(1040,390,-.085),(1130,540,-.066),(1120,660,-.060),(1080,730,-.060)],.0036)]
for pts,w in LS:
    B=np.array([(wx(X),np.interp(Y,[90,300,400,560,740,900,1100],[-.110,-.088,-.073,-.054,-.038,-.032,-.037])+(y+.09)*.12,wz(Y)) for X,Y,y in pts])
    for j in range(4):
        o=(j-1.5)*.0026; P=[];N=[]; f=R.uniform(.8,1.03) if j else 1
        for i in range(20):
            t=i/19*f; p=cat(B,min(1,t)); p=p+np.array([o*(.5+1.6*t)+.0018*math.sin(t*9+j*2),.0018*math.cos(j*2.2+t*4),0]); r=bv.find_nearest(Vector(p)); nn=np.array(r[1]); dd=(p-np.array(r[0]))@nn; lim=.0035+.001*j
            if t>.06 and r[3]<.03 and dd<lim: p=p+nn*(lim-dd)
            P.append(p); N.append((p[0]*9,-1,.1))
        lock(sm(P,2),w*(.62 if j in(1,2) else .34),.0022,N,6,R.random(),.02,0)
# tơ gáy và mai
for i in range(34):
    s=R.choice((-1,1)); a=s*(R.uniform(2.65,3.1) if i<20 else R.uniform(.9,1.25)); p0=hp(a); d=np.array([math.sin(a),-math.cos(a),0]); L=R.uniform(.018,.034); P=[p0+d*(-.001+.006*t+.004*t*t)+np.array([0,0,.010-(L+.01)*t])+np.array([d[1],-d[0],0])*R.uniform(-.2,.2)*L*t for t in np.linspace(0,1,8)]; lock(sm(P,1),.0014,.0012,[d]*8,4,R.random(),.4,0)
V=np.array(V,float); n=len(V); me=bpy.data.meshes.new('hair'); me.from_pydata(V.tolist(),[],F); me.update(); o=bpy.data.objects.new('hair',me); bpy.context.scene.collection.objects.link(o); k=np.array(K)
col=np.array([srgb('#171012') if t<0 else np.array(srgb('#33272a'))*(.8+.5*t) for t in k[:,2]]); 
for nm,arr in (('col',np.concatenate([col,np.ones((n,1))],1)),('kd',np.concatenate([np.full((n,1),9.),k[:,:2],np.ones((n,1))],1))): c=me.color_attributes.new(nm,'FLOAT_COLOR','POINT'); c.data.foreach_set('color',arr.astype(np.float32).ravel())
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
