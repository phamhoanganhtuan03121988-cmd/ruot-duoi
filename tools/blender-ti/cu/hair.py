import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from ref import *; import random
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('a.blend')); D=bpy.data.objects; HS=bpy.context.scene['HS']; pv=PV; R=random.Random(11); h=D['head']; bv=BVHTree.FromObject(h,bpy.context.evaluated_depsgraph_get())
C=np.array([0,-.016,1.690]); w2=lambda p: pv+(np.asarray(p,float)-pv)*HS; C2=w2(C)
def surf(d,off): # điểm trên sọ theo hướng d
    d=Vector(d).normalized(); r=bv.ray_cast(Vector(C2)+d*.4,-d,.4); 
    if r[0] and abs(r[0].x)>.0655 and r[0].z>1.50: r=(Vector(C2)+d*(.0655/abs(d.x)),)
    return (np.array(r[0]),np.array(d)) if r[0] else (C2+np.array(d)*.12,np.array(d))
def line(a): # chân tóc theo góc quanh đầu (0=trước)
    a=abs(a); return np.interp(a,[0,.5,.9,1.15,1.35,1.6,1.9,2.3,3.15],[1.735,1.733,1.715,1.670,1.632,1.655,1.628,1.578,1.556])
wh=np.array([.18,.55,.80]); wh/=np.linalg.norm(wh); V=[];F=[];K=[]
def lock(P,N,w,th,k=8,tone=0):
    P=np.array(P); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; n=np.array(N); n-=t*(n*t).sum(1)[:,None]; n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; b=np.cross(t,n); m=len(P); q=np.linspace(0,1,m); W=w*np.power(np.clip(np.sin(np.clip(.22+q*.80,0,1)*np.pi),0,1),.62)*(1-.25*q); W[-1]=.0002; H=th*np.power(W/w,.8); s=len(V)
    for i in range(m):
        for j in range(k): a=j/k*6.283; c,e=math.cos(a),math.sin(a); V.append(P[i]+b[i]*c*W[i]+n[i]*(e*H[i]*(1 if e>0 else .5)+H[i]*.25*math.cos(a*3)*0)); K.append((q[i]*.18,j/k,tone))
    for i in range(m-1):
        for j in range(k): F.append((s+i*k+j,s+i*k+(j+1)%k,s+(i+1)*k+(j+1)%k,s+(i+1)*k+j))
N=420
hv=co(h); ev=hv[(abs(hv[:,0])>.0705)&(hv[:,2]>1.49)&(hv[:,2]<1.62)]; EB=(ev[:,1].min()-.004,ev[:,1].max()+.001,ev[:,2].max()-.004); print('EAR',EB)
for i in range(N):
    y=1-1.86*(i+.5)/N; a=i*2.399963; r=math.sqrt(max(0,1-y*y)); d=np.array([math.sin(a)*r,-math.cos(a)*r,y]); p,_=surf(d,0); q0=pv+(p-pv)/HS; an=math.atan2(q0[0],-(q0[1]+.016))
    if q0[2]<line(an)+.004: continue
    front=float(ss(.25,.85,-d[1])*ss(.0,.35,d[2])); top=float(ss(.10,.55,d[2])); side=float(ss(.55,.9,abs(d[0]))); back=float(ss(.3,.8,d[1])); L=(.080+.020*front+.008*back+.004*side)*(1+.60*top*(1-.75*front))*(.85+.4*R.random())*HS; st=13 if top>.3 else 11; P=[];Nn=[]; dc=d.copy(); lay=.004+.008*max(0,d[2])*R.uniform(.5,1.1)
    for k in range(st):
        t=k/(st-1); p,nd=surf(dc,0); off=(lay+(.011-.006*top)*math.sin(min(1,t*1.25)*np.pi)*(.7+.5*front)+(.012+.016*front+.019*side+.014*back)*(1-.75*top)*max(0,t-.60)/.40*R.uniform(.5,1.2)+.006)*HS*1.35
        if k==0: jt_=1-.55*top; j1,j2,j3=R.uniform(-.35,.35)*jt_,R.uniform(-.35,.35)*jt_,R.uniform(-.2,.2)*jt_
        P.append(p+nd*off); Nn.append(nd); g=dc-wh*dc.dot(wh); g/=np.linalg.norm(g)+1e-9; tg=g+np.array([(.75-.10*top)*front*math.tanh((d[0]-.15)*8)+j1,j2*.6-.1*front,-.35-.55*t+j3-(.5*side)]); tg-=dc*tg.dot(dc); tg/=np.linalg.norm(tg)+1e-9; dc=dc+tg*(L/st/.118); dc/=np.linalg.norm(dc)
    P=np.array(P); ie=np.nonzero((abs(P[:,0])>.050)&(P[:,2]<EB[2]+.006)&(P[:,1]>EB[0])&(P[:,1]<EB[1]))[0] # chừa tai
    if len(ie):
        k=ie[0]
        if k<4: continue
        q_=np.linspace(0,k-1,st); P=np.stack([np.interp(q_,np.arange(st),P[:,c]) for c in range(3)],1); Nn=[Nn[int(round(z))] for z in q_]; P[-3:]+=np.outer([.15,.5,1],np.array(Nn[-1]))*.006
    for _ in range(4): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    W0=(.0140+.0065*R.random())*HS*(1-.40*front); T0=(.0062+.002*R.random())*HS
    if top<=.3: lock(P,Nn,W0,T0,8,R.random())
    else: # đỉnh đầu: mỗi lọn là bó sợi dài mềm chạy song song
        Nn=np.array(Nn); tg_=np.gradient(P,axis=0); bb=np.cross(tg_,Nn); bb/=np.linalg.norm(bb,axis=1)[:,None]+1e-9; tq=np.linspace(0,1,len(P))[:,None]
        for s_ in (-1,0,1): lock(P+bb*s_*W0*(.62+.25*tq*R.uniform(-1,1.4))+Nn*(-.0012*abs(s_)),Nn,W0*(.62 if s_==0 else .46),T0*.55,5,R.random())
# mái theo ảnh trước: (gốc, giữa, ngọn) bằng điểm ảnh
Zp=lambda v:(G0-v)/SC; Xp=lambda u:(u-CF)/SC
for (a1,b1),(a2,b2),(a3,b3),wd in (((535,103),(512,118),(468,150),.012),((533,103),(520,118),(500,149),.012),((536,104),(526,118),(506,147),.010),((528,102),(500,114),(462,140),.013),((522,102),(488,112),(452,136),.013),((520,102),(480,112),(446,152),.012),((516,102),(474,114),(449,166),.012),((540,103),(556,114),(560,150),.012),((542,103),(562,116),(566,164),.012),((545,103),(568,114),(574,150),.013),((538,102),(550,110),(553,136),.010),((548,103),(574,118),(570,182),.012),((512,102),(466,120),(455,186),.012),((530,102),(508,112),(484,146),.012),((515,102),(462,112),(436,140),.013),((550,102),(580,112),(588,144),.013)):
    # mỗi lọn ảnh tách thành vài sợi mảnh, ngọn toè nhẹ để hở trán
    for j_ in range(3):
        ja=(j_-1)*R.uniform(2.2,3.4); jt=(j_-1)*R.uniform(3.0,6.5)+R.uniform(-2,2); ju=R.uniform(-13,3) if j_!=1 else 2; P=[];Nn=[]; q=[np.array([Xp(u),Zp(v)]) for u,v in ((a1+ja,b1-2),(a2+ja*1.2,b2+ja*.5),(a3+jt,b3+ju))]
        for k in range(13):
            t=k/12; c=(1-t)**2*q[0]+2*t*(1-t)*q[1]+t*t*q[2]; r_=bv.ray_cast(Vector((c[0],-.4,c[1])),Vector((0,1,0)),.6)[0]; y=(r_.y if r_ else -.02)-(.008+.011*math.sin(t*2.6)+.0016*j_); y=max(y,-.115); P.append((c[0],y,c[1])); Nn.append((c[0]*8,-1,.5*(1-t)))
        P=np.array(P)
        for _ in range(3): P[1:-1,1]=(P[:-2,1]+2*P[1:-1,1]+P[2:,1])/4
        lock(P,Nn,wd*(.42 if j_==1 else .27),.0026,6,R.random())
# lọn bồng xoè hai bên thái dương và sau gáy, ngọn vểnh ra ngoài
for s in (-1,1):
    for i in range(26):
        t0=i/25; y0=-.052+.112*t0+R.uniform(-.006,.006); v0=R.uniform(112,140)+(18*max(0,t0-.45)); z0=(1465-v0)/816; hit=bv.ray_cast(Vector((s*.3,y0,z0)),Vector((-s,0,0)),.4)[0]; x0=abs(hit.x) if hit else .06; ln=R.uniform(.040,.062); out=R.uniform(.016,.031)*(1-.25*t0); P=[];Nn=[]
        for k in range(10):
            t=k/9; x=x0+.004+.007*math.sin(min(1,t*1.6)*1.571)+out*t**1.8; y=y0+(-.012+.030*t0)*t+.004*math.sin(t*5+i); z=z0-ln*t+.010*max(0,t-.72)/.28*R.uniform(.2,1); P.append((s*x,y,z)); Nn.append((s,0,.3))
        P=np.array(P)
        for _ in range(2): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
        lock(P,Nn,R.uniform(.0075,.0115),R.uniform(.0034,.0048),8,R.random())
# ép tóc nằm gọn trong lòng nón
import json; nj=json.load(open('non.json')); V=np.array(V,float); q=V-np.array(nj['hc']); ct,sn=math.cos(nj['tilt']),math.sin(nj['tilt']); y_=q[:,1]*ct+q[:,2]*sn; z_=-q[:,1]*sn+q[:,2]*ct; lim=np.maximum(.004,(1-(z_+.011)/nj['Hn'])*nj['Rn']*.97); r_=np.hypot(q[:,0],y_); k_=np.where(z_>-.01,np.minimum(1,lim/np.maximum(r_,1e-9)),1); print('EP',(k_<1).sum(),float(k_.min())); x2=q[:,0]*k_; y2=y_*k_; V=np.stack([x2,y2*ct-z_*sn,y2*sn+z_*ct],1)+np.array(nj['hc'])
hq=co(h)-np.array(nj['hc']); yy_=hq[:,1]*ct+hq[:,2]*sn; zz_=-hq[:,1]*sn+hq[:,2]*ct; print('SO CHAM NON',((zz_>0)&(np.hypot(hq[:,0],yy_)>(1-(zz_+.007)/nj['Hn'])*nj['Rn'])).sum())
me=bpy.data.meshes.new('hair'); me.from_pydata([list(map(float,v)) for v in V],[],F); me.update(); o=bpy.data.objects.new('hair',me); bpy.context.scene.collection.objects.link(o); n=len(V)
k=np.array(K); 
for nm,arr in (('col',np.tile((*srgb('#1b1411'),1),(n,1))),('kd',np.concatenate([np.full((n,1),9.),k[:,:2]*[1,1]+np.stack([k[:,2]*0,k[:,2]*0],1),np.ones((n,1))],1))): c=me.color_attributes.new(nm,'FLOAT_COLOR','POINT'); c.data.foreach_set('color',arr.astype(np.float32).ravel())
o.vertex_groups.new(name='head').add(list(range(n)),1,'REPLACE'); smooth(o)
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); print('HAIR',n,len(F)*2)
for q in list(D):
    if q is not o: bpy.data.objects.remove(q)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('hair.blend'))
