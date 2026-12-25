# Tóc Tí theo ảnh gốc: mỗi lọn là lá cong chụm đuôi + lọn con + vài sợi lẻ. exec trong hx.py
UN=.000258; YE=T0[1]; rg=np.random.default_rng(11)
# mặt trước: (u,v đơn vị ảnh, nhô mm [, y mm so với mắt]) ; bề ngang đơn vị
F=[
 # --- mái hất từ ngôi sang trái ảnh ---
 (110,[(100,455,16),(-60,440,20),(-200,385,22),(-300,290,20),(-345,190,14),(-350,95,9,48)]),
 (100,[(110,440,17),(-20,425,22),(-160,365,24),(-250,270,20),(-295,170,14),(-300,75,8,40)]),
 (96,[(120,425,18),(20,405,24),(-110,345,26),(-190,250,21),(-240,155,13),(-272,92,7)]),
 (84,[(125,410,18),(45,385,25),(-60,320,27),(-130,235,21),(-175,160,13),(-222,126,7)]),
 (56,[(120,395,18),(50,360,25),(-30,290,25),(-85,210,18),(-125,155,11),(-168,116,6)]),
 (62,[(130,400,18),(85,365,25),(30,300,26),(-5,230,20),(-35,165,12),(-80,120,6)]),
 (40,[(130,385,16),(100,345,22),(68,270,22),(35,205,16),(-10,155,10),(-62,127,6)]),
 (26,[(128,380,15),(104,330,19),(80,255,18),(45,195,13),(5,160,9),(-30,142,6)]),
 (46,[(60,400,20),(-40,360,25),(-120,290,24),(-170,210,17),(-205,155,10),(-250,120,6)]),
 # --- bên phải ảnh: đổ xuống thái dương ---
 (60,[(120,420,17),(175,390,22),(222,320,21),(250,235,15),(264,165,9),(252,104,6)]),
 (90,[(110,435,17),(190,415,23),(265,340,23),(305,235,18),(318,130,12,38),(322,30,7,46)]),
 (100,[(100,450,17),(200,440,22),(310,370,22,22),(365,260,18,40),(385,150,14,52),(400,60,10,60)]),
 (34,[(140,410,18),(200,370,23),(240,290,20),(268,205,14),(288,130,9),(292,70,6,30)]),
 # --- tóc bồng hai bên: nhiều lớp nối liền da đầu, đuôi vểnh ra ---
 (110,[(-150,440,16),(-255,380,16,30),(-315,280,13,40),(-335,170,11,50),(-338,60,9,58)]),
 (110,[(-170,440,18),(-290,380,18,26),(-360,270,16,38),(-385,160,13,50),(-385,40,10,62)]),
 (100,[(-140,455,20),(-280,410,22,16),(-385,310,20,30),(-425,215,16,44),(-455,120,12,56)]),
 (92,[(-120,450,20),(-270,400,22,14),(-380,315,20,24),(-440,262,16,34),(-500,240,12,42)]),
 (90,[(-170,430,18),(-300,360,20,20),(-390,260,18,32),(-440,185,15,44),(-492,122,10,52)]),
 (84,[(-200,420,18),(-330,310,18,44),(-400,190,16,58),(-430,130,13,66),(-470,60,9,74)]),
 (76,[(-240,380,16,30),(-330,250,15,52),(-365,150,13,64),(-385,70,11,74),(-410,0,8,82)]),
 (110,[(190,440,16),(280,380,16,30),(330,280,13,40),(342,170,11,50),(342,60,9,58)]),
 (110,[(180,450,18),(300,390,18,26),(370,280,16,38),(392,170,13,50),(388,50,10,62)]),
 (100,[(170,455,20),(300,410,22,18),(395,300,20,32),(432,190,16,46),(490,68,10,56)]),
 (90,[(200,440,18),(330,360,20,30),(410,250,18,44),(445,165,14,54),(488,95,10,62)]),
 (76,[(240,380,16,30),(330,250,15,52),(368,150,13,64),(388,70,11,74),(414,5,8,82)]),
]
# mặt bên (y mm so với mắt, v, nhô mm), đối xứng hai bên
Sd=[
 (44,[(28,230,7),(42,155,6),(50,60,5),(54,-30,4.5),(51,-118,3.5)]),
 (34,[(36,210,7),(48,140,6),(57,50,5),(61,-35,4.5),(60,-104,3.5)]),
 (84,[(-8,359,17),(20,255,15),(48,150,11),(66,60,8),(76,8,7)]),
 (74,[(4,300,14),(30,205,12),(52,110,9),(67,40,7),(72,-8,6)]),
 (90,[(0,390,18),(42,290,16),(82,185,13),(104,105,11),(112,60,9)]),
 (96,[(20,370,18),(72,250,17),(112,130,14),(124,10,12),(120,-90,9)]),
 (84,[(80,260,16),(118,110,14),(128,-50,12),(120,-190,9),(104,-300,6)]),
 (84,[(95,240,16),(130,60,14),(142,-110,12),(135,-250,9),(114,-370,6)]),
 (90,[(110,260,17),(148,60,16),(160,-120,13),(150,-280,9),(130,-405,6)]),
 (90,[(120,300,17),(165,90,17),(178,-90,14),(166,-270,10),(146,-425,6)]),
]
def fr3(q):
    x=q[0]; x=np.sign(x)*(290+(abs(x)-290)*.66) if abs(x)>290 else x; x*=UN; z=ZE+q[1]*UN
    if len(q)>3:
        y=YE+q[3]/1000; r=hb.ray_cast(Vector((np.sign(x)*.3,y,z)),Vector((-np.sign(x),0,0)),.29)[0]; bx=abs(r[0]) if r is not None else 0; return np.array([np.sign(x)*max(abs(x),bx+q[2]/1000*.6),y,z])
    r=hb.ray_cast(Vector((x,-.3,z)),Vector((0,1,0)),.4)[0]; y=r[1] if r is not None else hb.find_nearest(Vector((x,-.04,z)))[0][1]; return np.array([x,y-q[2]/1000,z])
def sd3(q,s):
    y=YE+q[0]/1000; z=ZE+q[1]*UN; r=hb.ray_cast(Vector((s*.3,y,z)),Vector((-s,0,0)),.3)[0]; p_=np.array(r) if r is not None else np.array(hb.find_nearest(Vector((s*.03,y,z)))[0])
    if abs(p_[0])>.079 and z<EB[1][2] and EB[0][1]<y<EB[1][1]: p_[0]=s*.076
    d_=p_-np.array([0,.02,1.600 if z>1.60 else z]); d_/=np.linalg.norm(d_)+1e-9; return p_+d_*q[2]/1000
def spl(K,n):
    K=np.array(K,float); m=len(K); out=[]
    for i in range(m-1):
        a,b,c,d=K[max(i-1,0)],K[i],K[i+1],K[min(i+2,m-1)]
        for u in np.linspace(0,1,12,endpoint=False): out.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    out.append(K[-1]); P=np.array(out); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return np.stack([np.interp(np.linspace(0,d[-1],n),d,P[:,c]) for c in range(3)],1)
FB=0.
def frame(Q):
    t=np.gradient(Q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; od=Q-c0; od/=np.linalg.norm(od,axis=1)[:,None]; od=od+FB*np.array([0,-1.,0]); od/=np.linalg.norm(od,axis=1)[:,None]; bt=np.cross(t,od); bt/=np.linalg.norm(bt,axis=1)[:,None]+1e-9; return t,bt,np.cross(bt,t),od
def leaf(Q,W,na,sh,cup=.30,ur=.30,mg=.0020,pw=2.2):
    global nv
    n=len(Q); u=np.linspace(0,1,n); t,bt,nn,od=frame(Q); w=W/2*np.minimum(1,.62+u*1.6)*np.clip(1-u**pw,0,1)**.85+.00015; s=np.linspace(-1,1,na); V=np.zeros((n,na,3)); N=V.copy()
    for k,sk_ in enumerate(s): V[:,k]=Q+bt*(sk_*w)[:,None]-nn*(cup*w*sk_**2)[:,None]; N[:,k]=nn*.85+bt*(sk_*.62)+od*.15
    V=V.reshape(-1,3); N=N.reshape(-1,3)
    for i in range(len(V)):
        r=hb.find_nearest(Vector(V[i])); d_=(Vector(V[i])-r[0]).dot(r[1])
        if d_<mg and r[3]<.03: V[i]+=np.array(r[1])*(mg-d_)
    V=hat(V); N/=np.linalg.norm(N,axis=1)[:,None]; u0=rg.uniform(0,.65); VP.append(V); VN.append(N); VU.append(np.stack([np.tile(u0+(s+1)/2*ur,n),np.repeat(u,na)],1))
    VC.append((sh*(.42+.72*u)[:,None]*(1-.45*np.abs(s)**2)[None]).ravel()*rg.uniform(.9,1.1)); a=np.arange(n-1)[:,None]*na+np.arange(na-1)[None]; a=a.ravel()+nv; VI.append(np.stack([a,a+1,a+na+1,a,a+na+1,a+na],1).ravel()); nv+=n*na
def lock(P,W,sub=4,wis=4):
    n=13; Q=spl(P,n); L_=np.linalg.norm(np.diff(Q,axis=0),axis=1).sum()
    e=(abs(Q[:,0])>.066)&(abs(Q[:,0])<.0885)&(Q[:,1]>EB[0][1]+.004)&(Q[:,1]<EB[1][1]-.002)&(Q[:,2]<EB[1][2]-.006)&(Q[:,2]>EB[0][2])
    if e.any():
        k0=int(np.argmax(e))
        if k0<4: return
        Q=spl(Q[:k0+1],n)
    t,bt,nn,od=frame(Q); u=np.linspace(0,1,n); b=rg.uniform(.62,1.18); leaf(Q,W,5,.78*b)
    for j in range(sub):
        a=(j+.5)/sub*2-1+rg.uniform(-.15,.15); e_=rg.uniform(.78,1.0) if abs(a)>.3 else rg.uniform(.9,1.03); q=np.stack([np.interp(u*min(e_,1),u,Q[:,c]) for c in range(3)],1); spread=a*W/2*(np.minimum(1,.6+u)*(1-.55*u**2)); q=q+bt*(spread+a*rg.uniform(0,.10)*W*u**3)[:,None]+nn*(rg.uniform(.0006,.0030)*np.sin(np.pi*np.minimum(1,u*.85+.12)))[:,None]
        leaf(q,W*rg.uniform(.34,.52),3,rg.uniform(.80,1.25)*b,.35,.16,.0026,1.9)
    for j in range(wis):
        a=rg.uniform(-1,1); q=np.stack([np.interp(u*rg.uniform(.85,1),u,Q[:,c]) for c in range(3)],1)+bt*(a*W*.52*(1-.35*u**2)+rg.uniform(-1,1)*.10*W*u**2)[:,None]+nn*(rg.uniform(.001,.0045)*np.sin(np.pi*np.minimum(1,u*.8+.15)))[:,None]; leaf(q,rg.uniform(.0012,.0026),2,rg.uniform(.9,1.5)*b,.0,.05,.0026,1.6)
for w_,K in F:
    FB=1.1 if len(K[-1])>3 and abs(K[-1][0])>330 else 0.
    lock([fr3(q) for q in K],w_*UN*(1.0 if FB else 1.16))
FB=0.
for s in (1,-1,1,-1):
    for w_,K in Sd: j_=rg.uniform(-1,1,(len(K),3))*[3,14,1.2]; j_[0]*=.3; lock([sd3(np.array(q)+j_[i],s) for i,q in enumerate(K)],w_*UN*rg.uniform(.9,1.1))
nb=0
for L_ in LK: # gáy: giữ đường lọn đo từ ảnh sau lưng
    P=np.array(L_[0])/1000+T0
    if P[-1][1]<.052 or abs(P[-1][0])>.070: continue
    P[:,2]-=np.linspace(0,1,len(P))**2*rg.uniform(.0,.020); P[:,0]+=np.linspace(0,1,len(P))**2*rg.uniform(-.006,.006); nb+=1; lock(P[::2] if len(P)>6 else P,L_[1]*rg.uniform(2.6,3.4)/1000,4,3)
for k_ in range(26):
    x_=(k_/25*2-1)*.062+rg.uniform(-.003,.003); z0=ZE+rg.uniform(.035,.075); z1=ZE-rg.uniform(.088,.118); P=[]
    for f_ in np.linspace(0,1,6):
        z_=z0+(z1-z0)*f_; xx=x_*(1-.16*f_); r=hb.ray_cast(Vector((xx,.35,z_)),Vector((0,-1,0)),.4)[0]
        if r is not None: P.append([xx+rg.uniform(-.002,.002),r[1]+.007*(1-.5*f_)+.004*np.sin(3*f_),z_])
    if len(P)>3: lock(P,rg.uniform(.018,.026),4,3)
print('MID lon toc: gay',nb,'dinh',nv)
