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
C=np.array([0,-.004,1.528]); RD=np.array([.101,.103,.102]); BN0=np.array([-.012,.080,1.468])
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
        t=i/(n-1); d=d0*(1-t)+d1*t; g=math.sin(math.pi*t**.75); d=d+np.array([s*(.95*fr)*g,-.12*fr*g,.10*fr*g])+np.array([jit*g*.25,0,0]); e,sk,d=dist(d); L=max(e,sk+.0125); k=float(ss(0,.22,t)); r=(l0+.0015)*(1-k)+(L+lay)*k; q=float(ss(.80,1,t)); p=C+d*r; rt=BN0+.024*(d-d1*(d@d1))/(np.linalg.norm(d-d1*(d@d1))+1e-6); P.append(p*(1-q)+rt*q); N.append(d)
    return sm(P,2),N
# tóc rẽ ngôi giữa, chải sát hai bên về gáy, nằm dưới khăn
ED=lambda a:np.interp(abs(a),[0,.35,.75,1.1,1.45,1.8,2.2,2.7,3.15],[1.582,1.580,1.572,1.560,1.546,1.530,1.508,1.482,1.470])
LOW=lambda a:np.interp(abs(a),[0,.10,.35,.55,.75,.95,1.3,1.6,1.85,2.05,2.5,3.15],[1.566,1.563,1.552,1.536,1.516,1.500,1.494,1.508,1.486,1.462,1.440,1.434])
def sf(a,z,off): # điểm trên tóc theo góc và độ cao
    d=np.array([math.sin(a),-math.cos(a),0]); o=np.array([0,-.004,z]); r=bv.ray_cast(Vector(o+d*.4),Vector(-d),.4)[0]; s_=np.linalg.norm(np.array(r)-o) if r else .05
    if abs(d[0])*s_>.079: s_=.079/abs(d[0])
    k=max(1-((z-C[2])/.106)**2,.05)**.5; e_=1/np.linalg.norm(d/np.array([.093,.100])@np.eye(2)) if 0 else 1/math.hypot(d[0]/.0925,d[1]/.099); s_=max(s_+.004,e_*k*(1 if z>1.50 else .97)); return o+d*(s_+off),np.array([d[0],d[1],.25])
def swe(s,a0,a1,f0,f1,off,n=18,wv=0.,ph=0.):
    P=[];N=[]
    for i in range(n):
        t=i/(n-1); a=a0+(a1-a0)*t; f=f0+(f1-f0)*t; lo,hi=LOW(a),ED(a)+.022; z=lo+(hi-lo)*f+wv*math.sin(t*7+ph); q=float(ss(0,.10,t)) if a0<.3 else 1; p,d=sf(s*a,z,off*q-.0035*(1-q)); P.append(p); N.append(d)
    return sm(P,2),N
nb=24
for s_ in (1,-1): # nền tối
    s0=len(V); A_=np.linspace(.0,3.16,60)
    for a in A_:
        for j in range(nb): f=j/(nb-1); p,d=sf(s_*a,LOW(a)+(ED(a)+.03-LOW(a))*f,-.0045); V.append(p); K.append((j*.01,.5,-1)); WT.append(None)
    for i in range(len(A_)-1):
        for j in range(nb-1): F.append((s0+i*nb+j,s0+(i+1)*nb+j,s0+(i+1)*nb+j+1,s0+i*nb+j+1))
for s_ in (1,-1):
    for i in range(80): a0=R.choice((.015,.02,.03,R.uniform(.03,.5),R.uniform(.3,1.6))); f=(i+.5)/80; P,N=swe(s_,a0,min(3.1,a0+R.uniform(1.6,3.0)),f*1.0,f*.9+R.uniform(-.06,.06),R.uniform(-.0005,.0030),20,.0012,i); lock(P,R.uniform(.0050,.0080),R.uniform(.0028,.0044),N,7,R.random(),.5,.5)
    for i in range(46): a0=R.uniform(.02,1.8); f=R.random(); P,N=swe(s_,a0,min(3.1,a0+R.uniform(.9,2.0)),f,f+R.uniform(-.15,.15),R.uniform(.002,.0050),18,.002,i); lock(P,R.uniform(.0016,.0034),.0020,N,5,R.random(),.25,.3)
    for i in range(20): a0=R.uniform(.02,1.5); f=R.uniform(0,.8); P,N=swe(s_,a0,a0+R.uniform(.6,1.4),f,f+R.uniform(-.3,.2),R.uniform(.004,.0075),16,.003,i); lock(P,.0010,.0009,N,4,R.random(),.2,.3)
# ===== bím tóc 3 lọn, vắt sau vai phải =====
def cat(P,t):
    x=np.clip(t,0,1)*(len(P)-1); i=min(int(x),len(P)-2); f=x-i; g=lambda j:P[max(0,min(len(P)-1,j))]; return .5*((2*g(i))+(g(i+1)-g(i-1))*f+(2*g(i-1)-5*g(i)+4*g(i+1)-g(i+2))*f*f+(3*g(i)-3*g(i+1)+g(i+2)-g(i-1))*f**3)
qs=np.linspace(0,1,60); CL=np.array([cat(PC,q) for q in qs]); T=np.gradient(CL,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; U=np.array([.75,.55,.35]); FR=[]
for t in T: U=U-t*(U@t); U/=np.linalg.norm(U); FR.append((U.copy(),np.cross(t,U)))
FR=np.array(FR); jq=[0,2/7,3/7,4/7,5/7,6/7]
def tw_(q):
    w=np.zeros(len(BN)); i=int(np.searchsorted(jq,q,side='right'))-1
    if q<.05: w[bi['head']]=1-q/.05
    f=float(ss(-.5,.5,(q-jq[i])/(1/7))) if i>0 else 1; r=1-w.sum()
    if i==0: w[bi['p0']]+=r
    else: w[bi[f'p{i}']]+=r*f; w[bi[f'p{i-1}']]+=r*(1-f)
    return w
def at_(q): return np.array([np.interp(q,qs,CL[:,k]) for k in range(3)]),[np.array([np.interp(q,qs,FR[:,m,k]) for k in range(3)]) for m in (0,1)]
wd=lambda q:np.interp(q,[0,.10,.35,.6,.80],[.019,.023,.0225,.0195,.0135]); QE=.80; NT=5.2
for k_ in range(3):
    for j in range(17): # mỗi lọn gồm nhiều sợi to
        a0=j*2.4; rr=math.sqrt((j+.5)/17); P=[];N=[];Wg=[]; n=62
        for i in range(n):
            q=QE*i/(n-1); th=2*np.pi*(q/QE*NT+k_/3); w=wd(q); c,e=at_(q); ctr=c+e[0]*w*.98*math.sin(th)+e[1]*w*.50*math.sin(2*th)
            tx=math.cos(th); sc=w*.60; o=e[0]*math.cos(a0+q*3)*rr*sc*(1-.25*abs(tx))+e[1]*math.sin(a0+q*3)*rr*sc*.85; P.append(ctr+o); d=o/(np.linalg.norm(o)+1e-9); N.append(d); Wg.append(tw_(q))
        lock(P,R.uniform(.0048,.0066)*(1.25 if rr<.5 else 1),.0040,N,6,-1 if rr<.35 else R.random(),.8,.75,Wg)
for i in range(40): # chỏm đuôi
    th=i*2.4; rr=math.sqrt((i+.5)/40); P=[];N=[];Wg=[]; L=R.uniform(.82,1.0)
    for j in range(12): q=.795+(1.0-.795)*L*j/11; c,e=at_(q); s=(q-.795)/.205; r_=np.interp(s,[0,.25,.6,1],[.0085,.0155,.0150,.004]); d=e[0]*math.cos(th+s)+e[1]*math.sin(th+s); P.append(c+d*r_*rr); N.append(d); Wg.append(tw_(q))
    lock(P,.0042,.0030,N,5,R.random(),.6,0,Wg)
for i in range(26): # sợi tơ tuột khỏi bím
    q0=R.uniform(.02,.7); th=R.uniform(0,6.28); P=[];N=[];Wg=[]
    for j in range(8): q=q0+.09*j/7; c,e=at_(q); d=e[0]*math.cos(th+j*.12)+e[1]*math.sin(th+j*.12); P.append(c+d*(wd(q)*1.35+.006*math.sin(j/7*3.14))); N.append(d); Wg.append(tw_(q))
    lock(P,.0011,.0009,N,4,R.random(),.3,0,Wg)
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
for i in range(12):
    s=R.choice((-1,1)); a=s*R.uniform(.9,1.25); p0=hp(a); d=np.array([math.sin(a),-math.cos(a),0]); L=R.uniform(.018,.034); P=[p0+d*(-.001+.006*t+.004*t*t)+np.array([0,0,.010-(L+.01)*t])+np.array([d[1],-d[0],0])*R.uniform(-.2,.2)*L*t for t in np.linspace(0,1,8)]; lock(sm(P,1),.0014,.0012,[d]*8,4,R.random(),.4,0)
# ===== khăn trùm + đuôi khăn + dây buộc bím (hp.py) =====
LEA,ROPE,MAT,GOURD,METAL=range(5); PUR,SKF,SLV,GOLD,SASH,BRN,WRP,SOLE,PAPER,FLAP,TAS=range(10,21); P=[]
exec(open('hp.py',encoding='utf8').read())
def setw(o,W):
    for j in np.nonzero(W.sum(0)>1e-6)[0]:
        g=o.vertex_groups.get(BN[j]) or o.vertex_groups.new(name=BN[j])
        for i in np.nonzero(W[:,j]>1e-4)[0]: g.add([int(i)],float(W[i,j]),'REPLACE')
def fixn(ob): bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return ob
VH=np.array(V); hb=BVHTree.FromPolygons(VH.tolist(),[tuple(f) for f in F]); OL='#7d7950'
# trục khăn: mép trước nằm sát chân tóc, mép sau ở gáy
KN=np.array([.004,.108,1.486]); na,nb_=120,34; SV=[];uv=[]
edge=lambda a:np.interp(abs(a),[0,.35,.75,1.1,1.45,1.8,2.2,2.7,3.15],[1.582,1.580,1.572,1.560,1.546,1.530,1.508,1.482,1.470]) # a=0 trước
apex=np.array([0,.018,1.66])
for i in range(nb_+1):
    q=i/nb_
    for j in range(na):
        a=j/na*2*np.pi-np.pi; ze=edge(a); de=np.array([math.sin(a),-math.cos(a),(ze-C[2])/.105]); de/=np.linalg.norm(de); dt=apex-C; dt/=np.linalg.norm(dt); d=de*(1-q)+dt*q if 1 else 0; d/=np.linalg.norm(d)
        r0=hb.ray_cast(Vector(C+d*.4),Vector(-d),.4)[0]; r=np.linalg.norm(np.array(r0)-C) if r0 else .1; r1=1/np.linalg.norm(d/np.array([.1020,.1085,.1085])); r=max(r1,r+.0036) if q>.04 else max(r1*.99,r+.0030)
        dk=KN-C; dk/=np.linalg.norm(dk); u=np.cross(dk,[1,0,0]); u/=np.linalg.norm(u); v=np.cross(dk,u); an=math.atan2(d@u,d@v); near=math.acos(np.clip(d@dk,-1,1)); g=ss(2.6,.5,near) # nếp gấp toả từ nút
        fo=(.0030*math.sin(an*9+near*1.6)+.0016*math.sin(an*17+near*3+1))*g+.0011*math.sin(near*7+an*2)+.0012*ns(np.array([d*4]),1.7)[0]; fo+=.0022*math.exp(-(q/.035)**2)+.0014*math.sin(q*30+math.sin(a*2)*1.2)*ss(.30,.05,q)
        r+=fo*(1-ss(.45,.16,near)*.4); r=r*(1-ss(.40,.05,near)*.05); SV.append(C+d*r); uv.append((a*.11,q*.17))
SV=np.array(SV); G_=grid(nb_+1,na,False,True); rim=SV[:na]; inn=np.array([p+(C-p)/np.linalg.norm(C-p)*.0055 for p in rim]); inn2=np.array([p+(C-p)/np.linalg.norm(C-p)*.0065+[0,0,.022] for p in rim]); VV=np.concatenate([inn2,inn,SV]); 
o_=fixn(add(VV,grid(nb_+3,na,False,True),PUR,OL,'head',[(0,0)]*(2*na)+uv))
def knot(c,r,rot,seed):
    W_=[];u_=[]
    for i in range(17):
        for j in range(28): a_=i/16*np.pi; b=j/28*2*np.pi; d_=np.array([math.sin(a_)*math.cos(b),math.sin(a_)*math.sin(b),math.cos(a_)]); w=1+.10*math.sin(b*3+a_*4+seed)+.07*math.sin(a_*9+b*2); W_.append(d_*np.array(r)*w); u_.append((b*.02,a_*.02))
    from mathutils import Euler; fixn(add(np.array(W_)@np.array(Euler(rot).to_matrix()).T+c,grid(17,28,False,True),PUR,OL,'head',u_))
knot(KN+[0,.006,0],(.021,.015,.018),(.2,.3,0),0); knot(KN+[.012,.002,-.004],(.013,.013,.016),(.2,-.5,.4),2)
def tail(dirs,w0,w1,ph,nu=12,nv=30):
    p=smoothp([KN+np.array(d) for d in dirs],nv+1); W_=[];u_=[]; t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
    for i in range(nv+1):
        q=i/nv; s=np.cross(t[i],[0,0,1.]); s/=np.linalg.norm(s)+1e-9; u=np.cross(s,t[i]); s=s*math.cos(.9+q*.5)+u*math.sin(.9+q*.5); u=np.cross(s,t[i]); w=np.interp(q,[0,.15,.6,.9,1],[.008,.017,w0,w1,w1*.75])
        for j in range(nu+1): a_=j/nu*2-1; W_.append(p[i]+s*w*a_+u*(.0045*math.sin(a_*5+ph+q*4)*(1.2-q*.5)+.006*math.sin(q*6+ph)*q)+t[i]*(.018*(a_*.5)*q)); u_.append((a_*.03,q*.18))
    W_=np.array(W_); N0=len(W_); m=W_.reshape(nv+1,nu+1,3); G1=grid(nv+1,nu+1); Q=np.repeat(np.linspace(0,1,nv+1),nu+1)
    ob=add(np.concatenate([W_,W_+[0,0,.0016]]),G1+[tuple(k+N0 for k in f_[::-1]) for f_ in G1],PUR,OL,None,u_+u_)
    def ww(ob,q): W=np.zeros((len(q),len(BN))); k0=ss(0,.12,q); k1=ss(.3,.7,q); W[:,bi['head']]=1-k0; W[:,bi['k0']]=k0*(1-k1); W[:,bi['k1']]=k0*k1; setw(ob,W)
    ww(ob,np.concatenate([Q,Q])); ed=np.concatenate([m[2:,0],m[-1,1:],m[2:-1,-1][::-1]]); q_=np.concatenate([np.linspace(2/nv,1,nv-1),np.ones(nu),np.linspace(2/nv,1-1/nv,nv-2)[::-1]]); o2=tube(ed,.0015,5,PUR,'#6c6945',None); ww(o2,np.repeat(q_,5))
tail([(0,.004,0),(.012,.040,-.008),(.026,.085,-.018),(.040,.135,-.040),(.050,.180,-.074)],.026,.020,.3); tail([(0,.004,-.004),(.004,.026,-.030),(.014,.050,-.068),(.026,.078,-.106),(.034,.100,-.142)],.024,.017,2.)
# dây vàng buộc bím
c,e=at_(.795); t=np.cross(e[0],e[1]); w=tw_(.795)
for i in range(5):
    cc=c+t*(i-2)*.0052; o_=tube([cc+(e[0]*math.cos(b)+e[1]*math.sin(b))*(.0135+.0008*(i%2)) for b in np.linspace(0,2*np.pi,25)],.0030,6,ROPE,'#c08a35',None,cap=False); setw(o_,np.tile(w,(len(o_.data.vertices),1)))
bpy.ops.object.select_all(action='DESELECT'); [o_.select_set(True) for o_ in P]; bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join(); SCF=bpy.context.object; SCF.name='scarf'; print('SCARF',len(SCF.data.vertices))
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
    if q is not o and q is not SCF: bpy.data.objects.remove(q)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('hair.blend'))
