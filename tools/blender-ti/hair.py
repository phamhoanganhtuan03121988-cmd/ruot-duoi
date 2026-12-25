# Tóc Tí: lọn to, nhiều lớp, bồng ra hai bên; mái rẽ lệch theo ảnh. mm quanh tâm hai mắt (x+, y trước = âm, z lên)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from ref import *; import random,json
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('a.blend')); D=bpy.data.objects; R=random.Random(4); h=D['head']; T0=np.array(bpy.context.scene['EY']).reshape(2,3).mean(0); q=(co(h)-T0)*1000
fc=[tuple(p.vertices) for p in h.data.polygons if not all(abs(q[v,0])>66 and q[v,2]<16 for v in p.vertices)]; bv=BVHTree.FromPolygons(q.tolist(),fc) # bỏ vành tai
AX=62.; V=[];F=[];K=[]
def surf(an,z): # điểm trên sọ theo góc quanh đầu và độ cao
    d=np.array([math.sin(an),-math.cos(an),0]); z=min(z,103); r=bv.ray_cast(Vector((d[0]*220,AX+d[1]*220,z)),Vector(-d),219)[0]
    p=np.array(r) if r else np.array([d[0]*20,AX+d[1]*20,z]); return p,d
def lock(P,N,w,th,k=10):
    P=np.array(P,float); 
    t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; n=np.array(N,float); n-=t*(n*t).sum(1)[:,None]; n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; b=np.cross(t,n); m=len(P); u=np.linspace(0,1,m); W=w*np.minimum(1,.55+u*3)*np.power(np.clip(1-np.clip((u-.42)/.58,0,1)**1.7,0,1),.85); W[-1]=.12; H=th*np.power(W/w,.7); s=len(V)
    for i in range(m):
        for j in range(k): a=j/k*6.28318; c,e=math.cos(a),math.sin(a); g=1+.16*math.cos(a*6); V.append(P[i]+b[i]*c*W[i]+n[i]*e*H[i]*(g if e>0 else .45)); K.append((u[i]*.18,j/k,0))
    for i in range(m-1):
        for j in range(k): F.append((s+i*k+j,s+i*k+(j+1)%k,s+(i+1)*k+(j+1)%k,s+(i+1)*k+j))
def bun(P,N,w,th,sp=5.,n=15): # một lọn = 3 múi chồng nhau, ngọn toè nhẹ
    P=np.array(P,float); N=np.array(N,float); u=np.linspace(0,1,len(P)); uu=np.linspace(0,1,n); P=np.stack([np.interp(uu,u,P[:,c]) for c in range(3)],1); N=np.stack([np.interp(uu,u,N[:,c]) for c in range(3)],1)
    for _ in range(3): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    t=np.gradient(P,axis=0); b=np.cross(t,N); b/=np.linalg.norm(b,axis=1)[:,None]+1e-9
    for s,wk,ln in ((0,.66,1.),(-1,.50,R.uniform(.66,.92)),(1,.50,R.uniform(.72,.97))):
        m=np.linspace(0,ln,n); Q=np.stack([np.interp(m,uu,(P+b*(s*(w*.46+sp*uu**2.2*R.uniform(.5,1.2)))[:,None])[:,c]) for c in range(3)],1); lock(Q-N*(.9*abs(s)),N,w*wk,th*(1 if s==0 else .85))
def fall(a0,a1,z0,z1,o0,om,o1,w,th): # lọn từ da đầu (góc a0, cao z0) đổ xuống ngọn (a1,z1); o*: độ phồng gốc, giữa, ngọn
    P=[];N=[]
    for i in range(12):
        t=i/11; an=math.radians(a0+(a1-a0)*t**1.3); z=z0+(z1-z0)*t**1.15; p,d=surf(an,z); o=np.interp(t,[0,.45,1],[o0,om,o1]) if t<.45 else om+(o1-om)*((t-.45)/.55)**1.6
        P.append(p+d*o); N.append(d+np.array([0,0,.35*(1-t)]))
    P=np.array(P); 
    for _ in range(4): P[1:-1,:2]=(P[:-2,:2]+2*P[1:-1,:2]+P[2:,:2])/4
    bun(P,N,w,th,5.5)
J=lambda a:R.uniform(-a,a)*(1.6 if a>=5 else 1)
for s in (-1,1):
    for a in np.arange(178,110,-8.5): z1=np.interp(a,[112,130,150,180],[-52,-82,-96,-98])+J(7); fall(s*(a+J(2)),s*(a+J(5)),6,z1,6,13,9+J(4),10.5,4.6)              # gáy
    for a in np.arange(176,112,-8.5): z1=np.interp(a,[115,135,180],[-28,-52,-70])+J(8); fall(s*(a+J(2)),s*(a+3+J(5)),40,z1,8,20,20+J(5),11.5,5.2)          # sau, lớp hai
    for a,z1,o1,w in ((57,-4,9,8),(64,-27,7,9),(71,-32,6,8),(79,0,20,9),(88,2,32,9.5),(97,0,36,9.5),(107,-10,36,10),(116,-24,30,10)): fall(s*(a+J(1.5)),s*(a+3+J(2)),46,z1+J(3),6,16,o1+J(3),w,4.8) # mai, trên tai
    for a in np.arange(50,176,9.5): z1=np.interp(a,[50,70,95,125,175],[20,12,8,-18,-42])+J(9); o1=np.interp(a,[50,70,95,125,175],[24,42,50,42,28])+J(6); fall(s*(a+J(3)),s*(a+6+J(5)),76,z1,10,30,o1,12.5,6) # lớp phồng
    for a in np.arange(48,178,12.): fall(s*(a+J(3)),s*(a+6+J(5)),92,34+J(9),12,32,np.interp(a,[48,80,175],[30,48,34])+J(5),13.5,6.2)                       # vòm
# mái: (gốc, giữa, ngọn) đo trên ảnh, mm; w; độ nhô
yb=lambda x,z:(lambda r:r.y if r and r.y<25 else np.interp(abs(x),[50,60,68],[2,14,30]))(bv.ray_cast(Vector((x,-300,z)),Vector((0,1,0)),600)[0])
FR=[((-14,98),(-60,80),(-92,14),13,20),((-20,98),(-70,84),(-104,30),12,24),((-6,98),(-44,74),(-66,17),12,15),((2,98),(-32,70),(-58,19),11.5,14),((8,96),(-20,64),(-49,26),11.5,14),((14,94),(-8,58),(-34,25),10,14),((18,92),(4,54),(-18,23),10,15),((21,88),(13,52),(-9,29),6,14),
    ((25,92),(38,70),(51,24),8,12),((28,96),(48,74),(58,15),11,14),((32,98),(62,84),(80,10),12,18),((34,99),(70,88),(98,24),13,23),((22,96),(30,80),(40,58),8,12),((-10,98),(-34,84),(-60,46),12,18),((30,99),(54,88),(72,40),12,19)]
FR+=[((4,103),(8,96),(12,74),12,17),((40,103),(38,97),(36,72),12,17),((22,106),(24,100),(25,84),12,19)]
for a,m,b,w,o in FR:
    P=[];N=[]
    for i in range(13):
        t=i/12; x,z=[(1-t)**2*a[c]+2*t*(1-t)*m[c]+t*t*b[c] for c in (0,1)]; y=yb(x,min(z,80))-(o*(.55+.6*math.sin(math.pi*min(1,t*1.15)))*(1-.35*t)); P.append((x,y,z)); N.append((x*.012,-1,.35*(1-t)))
    P=np.array(P)
    for _ in range(5): P[1:-1,1]=(P[:-2,1]+2*P[1:-1,1]+P[2:,1])/4
    bun(P,N,w,4.6,4.)
# vén lọn đâm qua vành tai vào sau tai: đẩy cả vòng, làm mượt dọc lọn
V=np.array(V); hb=BVHTree.FromPolygons(q.tolist(),[tuple(p.vertices) for p in h.data.polygons]); G=V.reshape(-1,15,10,3); nv=0
for g in G:
    dx=np.zeros(15); s=np.sign(g[:,:,0].mean()) or 1
    for i in range(15):
        c=g[i].mean(0)
        if not(56<c[1]<116 and -52<c[2]<15): continue
        for p in g[i]:
            r=hb.ray_cast(Vector((s*200,p[1],p[2])),Vector((-s,0,0)),200)[0]
            if r and s*r.x>58 and -1.5<s*p[0]-s*r.x+1.5<14: dx[i]=max(dx[i],s*p[0]-s*r.x+4)
    if dx.max()<=0: continue
    nv+=1; back=g[dx>0][:,:,1].mean()>80
    if back: dx=np.where(dx>0,np.maximum(0,113-g[:,:,1].min(1)),0)
    e=dx.copy()
    for _ in range(6): e[1:-1]=np.maximum(dx[1:-1],(e[:-2]+2*e[1:-1]+e[2:])/4); e[-1]=max(dx[-1],e[-2])
    if back: g[:,:,1]+=e[:,None]
    else: g[:,:,0]-=s*e[:,None]
print('EAR ven',nv); V=G.reshape(-1,3)/1000+T0
nj=json.load(open('non.json')); q=V-np.array(nj['hc']); ct,sn=math.cos(nj['tilt']),math.sin(nj['tilt']); y_=q[:,1]*ct+q[:,2]*sn; z_=-q[:,1]*sn+q[:,2]*ct; lim=np.maximum(.004,(1-(z_+.024)/nj['Hn'])*nj['Rn']*.96); r_=np.hypot(q[:,0],y_); k_=np.where(z_>-.024,np.minimum(1,lim/np.maximum(r_,1e-9)),1); print('EP',(k_<1).sum(),float(k_.min())); x2=q[:,0]*k_; y2=y_*k_; V=np.stack([x2,y2*ct-z_*sn,y2*sn+z_*ct],1)+np.array(nj['hc'])
hq=co(h)-np.array(nj['hc']); yy_=hq[:,1]*ct+hq[:,2]*sn; zz_=-hq[:,1]*sn+hq[:,2]*ct; print('SO CHAM NON',((zz_>0)&(np.hypot(hq[:,0],yy_)>(1-(zz_+.007)/nj['Hn'])*nj['Rn'])).sum())
me=bpy.data.meshes.new('hair'); me.from_pydata([list(map(float,v)) for v in V],[],F); me.update(); o=bpy.data.objects.new('hair',me); bpy.context.scene.collection.objects.link(o); n=len(V); k=np.array(K)
for nm,arr in (('col',np.tile((*srgb('#1b1411'),1),(n,1))),('kd',np.concatenate([np.full((n,1),9.),k[:,:2],np.ones((n,1))],1))): c=me.color_attributes.new(nm,'FLOAT_COLOR','POINT'); c.data.foreach_set('color',arr.astype(np.float32).ravel())
o.vertex_groups.new(name='head').add(list(range(n)),1,'REPLACE'); smooth(o)
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); print('MIDhair',n,len(F)*2)
for q in list(D):
    if q is not o: bpy.data.objects.remove(q)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('hair.blend'))
