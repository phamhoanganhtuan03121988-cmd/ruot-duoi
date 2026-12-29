# ===== khăn lưng nâu, dây đỏ =====
def fixn(ob): bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return ob
n=120; m=34; V=[];uv=[]; zt,zb=1.142,1.030
for i in range(m+1):
    q=i/m; z0=zt+(zb-zt)*q
    for j in range(n):
        b=j/n*2*np.pi; z=z0+.006*math.sin(b+.6)*(1-abs(2*q-1)); hw=lerp(z0,[1.15,1.10,1.06,1.03],[.0955,.0965,.100,.105]); yf=lerp(z0,[1.15,1.08,1.03],[-.127,-.131,-.137]); yb=lerp(z0,[1.15,1.08,1.03],[.045,.048,.052]); f_=q*5.5+.45*math.sin(b+.4)+.30*math.sin(b*2+1)+.2*math.sin(b*3); w=abs(((f_)%1)-.5)*2; r_=.0055*(1-w**2.2)+.0065-.007*(abs(2*q-1)**14); V.append(((hw+r_)*math.sin(b),(yf+yb)/2-((yb-yf)/2+r_)*math.cos(b),z)); uv.append((b*.12,f_*.018))
ob=fixn(add(V,grid(m+1,n,False,True),SASH,'#54403a',None,uv)); Ws=np.zeros((len(V),len(BN))); zv=np.array(V)[:,2]; Ws[:,bi['spine']]=ss(1.05,1.11,zv); Ws[:,bi['hips']]=1-Ws[:,bi['spine']]; setw(ob,Ws); SB=BV(ob)
def around(th,z,off): # điểm trên khăn lưng theo góc
    d=np.array([math.sin(th),-math.cos(th),0]); c=np.array([0,-.042,z]); r=SB.ray_cast(Vector(c+d*.5),Vector(-d),.5); return (np.array(r[0]) if r[0] else c+d*.11)+d*off,d
for k_ in range(2):
    p_=[around(t_,1.078+.012*math.sin(t_*(1+k_)+k_*2)+.010*k_,.0035)[0] for t_ in np.linspace(0,2*np.pi,72,endpoint=False)]; o_=tube(np.array(p_+[p_[0]]),.0040,7,ROPE,'#8a3a2c','hips',cap=False)
kc,kd_=around(math.pi+.62,1.074,.010) # nút dây đỏ sau hông phải
def ball(c,r,rot,kind,col,bone,seed=0,na=16,nb_=24,am=1.):
    V=[];uv=[]
    for i in range(na+1):
        for j in range(nb_): a_=i/na*np.pi; b=j/nb_*2*np.pi; d_=np.array([math.sin(a_)*math.cos(b),math.sin(a_)*math.sin(b),math.cos(a_)]); w=1+am*(.10*math.sin(b*3+a_*4+seed)+.07*math.sin(a_*9+b*2)); V.append(d_*np.array(r)*w); uv.append((b*.02,a_*.02))
    from mathutils import Euler; V=np.array(V)@np.array(Euler(rot).to_matrix()).T+c; ob=fixn(add(V,grid(na+1,nb_,False,True),kind,col,bone,uv)); return ob
ball(kc,(.011,.009,.012),(0,.3,0),ROPE,'#8a3a2c','hips')
def rig_at(obs,th,z,mix=.75): # đồ đeo hông đi theo tà váy
    w=skw(np.array([[0,0,z]]),np.array([th]))[0]*mix; w[bi['hips']]+=1-w.sum()
    for ob in obs: ob.vertex_groups.clear(); setw(ob,np.tile(w,(len(ob.data.vertices),1)))
def skirt_y(x,z,s=1): # mặt ngoài cùng của tà sau
    r=[b_.ray_cast(Vector((x,s*.6,z)),Vector((0,-s,0)),1)[0] for b_ in SKB+[SB]]; r=[q.y*s for q in r if q is not None]; return s*max(r) if r else s*.06
def lat(c,pr,kind,col,bone,k=28,ax=None,uvs=(1,1)):
    ax=np.array(ax if ax is not None else (0,0,1.),float); ax/=np.linalg.norm(ax); e1=np.cross(ax,[0,1,0] if abs(ax[1])<.9 else [1,0,0]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); L=np.concatenate([[0],np.cumsum([math.hypot(pr[i+1][0]-pr[i][0],pr[i+1][1]-pr[i][1]) for i in range(len(pr)-1)])])
    V=[];uv=[]
    for (r_,z),l_ in zip(pr,L):
        for j in range(k+1): b=j/k*6.28318; V.append(np.array(c)+ax*z+(e1*math.cos(b)+e2*math.sin(b))*r_); uv.append((j/k*uvs[0],l_*uvs[1]))
    return fixn(add(V,grid(len(pr),k+1),kind,col,bone,uv))
# ---- túi da sau hông trái
i0=len(P); x0,z0=.066,.945; y0=skirt_y(x0,z0+.02)+.004; yaw=math.radians(180+22); from mathutils import Euler; Mb=np.array(Euler((math.radians(-10),0,yaw)).to_matrix()); bagc=np.array([x0,y0+.022,z0]); tw=lambda q:np.asarray(q,float)*.86@Mb.T+bagc
def bagm(V): z=V[:,2]/.06; V=V.copy(); V[:,0]*=1+.08*np.clip(-z,0,1)-.05*np.clip(z,0,1); V[:,1]*=1+.30*(1-z*z)*np.where(V[:,1]<0,1,.3); V+=.0016*ns(V,40)[:,None]; return V
rbox(tw((0,0,-.012)),(.052,.021,.050),.018,LEA,'#5a3a2b',None,rot=(math.radians(-10),0,yaw),n=14,mod=bagm)
W0=.064; pr=smoothp([(a_,b_,0) for a_,b_ in [(.026,.030),(.020,.050),(.002,.056),(-.016,.052),(-.028,.038),(-.0335,.018),(-.0365,-.004),(-.0370,-.016),(-.0365,-.022)]],24); V=[];uv=[]; nu=22
for lay in (0,1):
    for i,(y,z,_) in enumerate(pr):
        q=i/23
        for j in range(nu+1): a_=j/nu*2-1; dn=ss(.72,1,q)*(abs(a_)**5)*.014; V.append(tw((a_*W0*(1-.03*q),y-.0035*lay-.004*(q>.3),z+dn-.004*abs(a_)**6))); uv.append((j/nu,q))
k=24*(nu+1); F=grid(24,nu+1); F=F+[tuple(k+i for i in f_[::-1]) for f_ in F]; rim=list(range(nu+1))+[i*(nu+1)+nu for i in range(1,24)]+[23*(nu+1)+j for j in range(nu-1,-1,-1)]+[i*(nu+1) for i in range(22,0,-1)]; F+=[(rim[i],rim[(i+1)%len(rim)],k+rim[(i+1)%len(rim)],k+rim[i]) for i in range(len(rim))]
fixn(add(V,F,LEA,'#6b4634',None,uv)); fl=np.array(V[k:]).reshape(24,nu+1,3); nf=Mb@np.array([0,-1,0]); ed=np.concatenate([fl[8:,1],fl[-2,2:-2],fl[8:,-2][::-1]]); st(ed+nf*.0008,nf,None,.0085); tube(np.concatenate([fl[2:,0],fl[-1,1:-1],fl[2:,-1][::-1]]),.0019,6,LEA,'#452b20',None)
strap([tw((0,-.0445-.0006*i,z)) for i,z in enumerate(np.linspace(.012,-.040,10))],.0078,.0018,nf,None,'#744d38'); lat(tw((0,-.0535,-.020)),[(.0005,.004),(.004,.0035),(.0058,.0015),(.0062,-.001)],METAL,'#b0904e',None,14,nf)
for xx in (-.040,.040): strap(smoothp([around(math.pi-.55+xx*3,1.052,.004)[0],tw((xx,.024,.060)),tw((xx,.012,.030))],10),.0072,.0018,Mb@np.array([0,1.,0])*-1,None,'#6b4634',False)
rig_at(P[i0:],math.pi-.55,.93)
# ---- túi vải thắt dây sau hông phải
i0=len(P); x0,z0=-.058,.935; y0=skirt_y(x0,z0)+.034; c0=np.array([x0,y0,z0]); V=[];uv=[]
for i,(r_,z) in enumerate(smoothp([(a_,b_,0) for a_,b_ in [(.001,-.052),(.022,-.050),(.034,-.036),(.0365,-.014),(.031,.008),(.019,.026),(.0105,.036),(.0115,.041),(.019,.054),(.0205,.060)]],30)[:,:2]):
    g_=ss(-.02,.03,z)
    for j in range(40): b=j/40*2*np.pi; w=1+.13*g_*math.sin(b*9+z*20)+.04*math.sin(b*3+z*40); V.append(c0+np.array([r_*w*math.cos(b),r_*w*math.sin(b)*.82,z])); uv.append((b*.03,z))
fixn(add(V,grid(30,40,False,True),FLAP,'#a08a70',None,uv)); tube([c0+np.array([.0125*math.cos(b),.0108*math.sin(b),.037+.001*math.sin(b*2)]) for b in np.linspace(0,2*np.pi,25)],.0026,6,ROPE,'#8a3a2c',None,cap=False); lat(c0+[0,0,.052],[(.0005,0),(.017,.001)],FLAP,'#4d4032',None,20)
tube(smoothp([c0+[.004,.010,.038],c0*.5+kc*.5+[.004,.010,.02],kc],12),.0024,6,ROPE,'#8a3a2c',None); tube(smoothp([c0+[-.006,.011,.038],c0+[-.012,.018,.020],c0+[-.008,.030,-.004]],10),.0020,6,ROPE,'#8a3a2c',None); tube(smoothp([c0+[.004,.011,.038],c0+[.012,.020,.022],c0+[.013,.029,.004]],10),.0020,6,ROPE,'#8a3a2c',None)
rig_at(P[i0:],math.pi+.5,.93)
# ---- ống tre bên hông phải
i0=len(P); t_=math.pi+1.18; c0=around(t_,.955,0)[0]; c0=np.array([-.158,.040,.965]); ax=np.array([.16,-.08,1.]); BM='#a8843e'
lat(c0,[(.0005,-.062),(.0205,-.062),(.0225,-.060),(.0230,-.056),(.0215,-.052),(.0212,-.020),(.0226,-.016),(.0226,-.012),(.0212,-.008),(.0212,.030),(.0232,.034),(.0238,.036),(.0238,.056),(.0220,.060),(.010,.062),(.0095,.069),(.0005,.070)],GOURD,BM,None,24,ax)
for z in (-.047,.014,.032): lat(c0,[(.0212,z-.004),(.0238,z-.003),(.0238,z+.003),(.0212,z+.004)],LEA,'#5a3b28',None,24,ax)
d0=np.array([math.sin(t_),-math.cos(t_),0]); axn=ax/np.linalg.norm(ax); tube(smoothp([c0+axn*.033+d0*.024,c0+axn*.066+d0*.026,c0+axn*.095+d0*.008,around(t_,1.066,.006)[0]],14),.0022,6,LEA,'#5a3b28',None); tube(smoothp([c0+axn*-.046+d0*.024,c0+axn*-.075+d0*.028,c0+axn*-.100+d0*.026],8),.0018,6,LEA,'#5a3b28',None); tc=c0+axn*-.104+d0*.026
for i in range(16): a_=i*2.4; r_=.0055*math.sqrt((i+.5)/16); tube([tc+np.array([math.cos(a_)*r_*.6,math.sin(a_)*r_*.6,0]),tc+np.array([math.cos(a_)*r_*1.8,math.sin(a_)*r_*1.8,-.030-.003*(i%3)])],.0016,4,TAS,'#7a5236',None)
rig_at(P[i0:],math.pi+1.2,.93)
# ---- khăn đỏ nâu có tua bên hông trái, thả xuống sau
def drape(th0,th1,z1,off,ph,nu=20,nv=44,col='#84382c'):
    V=[];uv=[];Q=[]
    for i in range(nv+1):
        q=i/nv; wd=.30+.70*ss(0,.45,q); tm=(th0+th1)/2+.22*q
        for j in range(nu+1):
            a_=j/nu; th=tm+(a_-.5)*(th1-th0)*wd; z=1.072+(z1-1.072)*q-.018*(a_-.5)*q; p=skp(th,min(z,1.045),0); d=np.array([math.sin(th),-math.cos(th),0]); b0=around(th,1.075,.006)[0]; k=ss(.0,.13,q); f=.0085*math.sin(a_*13+ph+q*1.5)*(1-.45*q)+.010*q*math.sin(q*5+ph); pp=p+d*(off+f+.012*q); pp[2]=z; V.append(b0*np.array([1,1,0])*(1-k)+pp*np.array([1,1,0])*k+np.array([0,0,z])); uv.append((a_*.12,q*.45)); Q.append(q)
    V=np.array(V); m=V.reshape(nv+1,nu+1,3); Q=np.array(Q)
    def ww(o_,q): W=np.zeros((len(q),len(BN))); k2=ss(.30,.70,q); k0=ss(.0,.12,q); W[:,bi['hips']]=1-k0; W[:,bi['sash']]=k0*(1-k2); W[:,bi['sash2']]=k0*k2; return setw(o_,W)
    F=grid(nv+1,nu+1); N0=len(V); d2=V-np.array([0,.0,0]); inn=V+np.stack([-np.sin((th0+th1)/2)*np.ones(N0)*.002,np.cos((th0+th1)/2)*np.ones(N0)*.002,np.zeros(N0)],1); ob=add(np.concatenate([V,inn]),[f_[::-1] for f_ in F]+[tuple(i+N0 for i in f_) for f_ in F],SASH,col,None,uv+uv); ww(ob,np.concatenate([Q,Q]))
    ed=np.concatenate([m[5:,0],m[-1,1:],m[5:-1,-1][::-1]]); o_=tube(ed,.0018,5,SASH,col); ww(o_,np.clip((1.072-co(o_)[:,2])/(1.072-z1),0,1))
    for i in range(34): # tua
        a_=(i+.5)/34*nu; j=int(a_); p=m[-1,j]*(1-a_+j)+m[-1,min(nu,j+1)]*(a_-j); L=.026+.006*R.random(); o_=tube([p+[0,0,.002],p+[R.uniform(-.002,.002),R.uniform(-.002,.002),-L*.5],p+[R.uniform(-.004,.004),R.uniform(-.004,.004),-L]],[.0013,.0015,.0008],4,SASH,'#8f4436'); ww(o_,np.ones(len(o_.data.vertices)))
drape(1.62,2.42,.640,.018,.4); drape(1.95,2.62,.760,.030,2.2,18,34,'#7a3227')
# ===== gùi tre =====
BZ=.985; TH_=.262; ax=np.array([0,.17,1.]); ax/=np.linalg.norm(ax); BC=np.array([0,.160,BZ]); CH='chest'; TAN='#a57a42'
br=lambda q:.090+.036*q**.8+.004*math.sin(q*3.1)
pr=[(br(q),q*TH_) for q in np.linspace(0,1,26)]
V=[];uv=[]; k=64; e1=np.array([1.,0,0]); e2=np.cross(ax,e1); bk=lambda b,r,h:BC+ax*h+(e1*math.cos(b)*1.06+e2*math.sin(b)*.94)*r
def shell(pr,kind,col,uvk=1.):
    V=[];uv=[]
    for r_,h_ in pr:
        for j in range(k+1): b=j/k*6.28318; V.append(bk(b,r_,h_)); uv.append((j/k,h_/TH_*uvk))
    return V,uv
V,uv=shell(pr,0,0); fixn(add(V,grid(26,k+1),MAT,TAN,CH,uv)); V,uv=shell([(br(1)-.004,TH_),(br(.85)-.004,TH_*.85),(.0005,TH_*.83)],0,0); add(V,grid(3,k+1),SOLE,'#3b2f1c',CH,uv); V,uv=shell([(br(0),0),(.0005,.004)],0,0); fixn(add(V,grid(2,k+1),SOLE,'#6b4a28',CH,uv))
def hoop(h,r,w,col=TAN,tw_=0,n=3): # vành nan bện
    for i in range(n):
        ph=i/n*6.283; pts=[]
        for b in np.linspace(0,2*np.pi,121): a_=b*tw_+ph; pts.append(bk(b,r+w*.7*math.cos(a_),h+w*.7*math.sin(a_)))
        tube(pts,w*.72,6,ROPE,col,CH,cap=False)
hoop(TH_,br(1)+.001,.0085,'#b08a50',14); hoop(TH_-.030,br(.9)+.003,.0036,'#8f6735',18); hoop(.004,br(0)+.001,.0075,'#a27a44',11); hoop(.036,br(.14)+.003,.0036,'#8f6735',15)
for b in np.linspace(0,2*np.pi,10,endpoint=False)+.31: strap([bk(b,br(q)+.0025,q*TH_) for q in np.linspace(.0,1.,16)],.0052,.0016,np.array([math.cos(b),math.sin(b),0]),CH,'#94703c',False)
# thảo mộc, hoa trắng, quả đỏ, ống tre
top=BC+ax*(TH_*.90)
def leaf(p,d,L,w,col,up): # lá cong hai mặt, có gân giữa
    d=np.array(d,float); d/=np.linalg.norm(d); s=np.cross(d,up); s/=np.linalg.norm(s)+1e-9; u=np.cross(s,d); V=[];uv=[]; n_=9; bend=R.uniform(.15,.55)
    for i in range(n_):
        t=i/(n_-1); c=p+d*L*t-np.array([0,0,1.])*bend*L*t*t*.7; W=w*math.sin(math.pi*min(1,t**.75*.97+.02))**.9+.0006
        for a_ in (-1,-.5,0,.5,1): V.append(c+s*W*a_+u*(abs(a_)*W*.45+.0016*math.sin(t*17+a_*2)*abs(a_))); uv.append((a_*.5+.5,t))
    F=grid(n_,5); nn=len(V); add(np.concatenate([np.array(V),np.array(V)-u*.0006]),F+[tuple(i+nn for i in f_[::-1]) for f_ in F],PAPER,col,CH,uv+uv)
GR=['#4f7d2c','#3f6a28','#6a9636','#5c8a34','#477433']
def sprig(x,y,h,lean,nl,L): # cành nhiều lá
    b=top+e1*x+e2*y; tip=b+np.array([lean[0],lean[1],h]); pts=smoothp([b,b*.5+tip*.5+[lean[0]*-.1,0,.01],tip],10); tube(pts,[.0022]*9+[.0012],5,GOURD,'#5a6e30',CH)
    for i in range(nl): t=.28+.72*i/(nl-1); p=pts[int(t*9)]; a_=i*2.4+x*40; dd=np.array([math.cos(a_),math.sin(a_),.55+.5*t]); leaf(p,dd,L*R.uniform(.8,1.15),L*.20,R.choice(GR),np.array([0,0,1.]))
    leaf(tip,np.array([lean[0]*3,lean[1]*3,.10]),L*1.1,L*.20,R.choice(GR),np.array([0,1.,.1]))
for a in ((.070,.030,.115,(.060,.030),7,.074),(.045,-.030,.125,(.035,.0),7,.070),(.085,-.010,.075,(.075,.0),6,.066),(.020,.055,.100,(.018,.055),6,.066),(.060,.065,.060,(.050,.065),6,.060),(-.075,.045,.050,(-.050,.050),5,.052)): sprig(*a)
for i in range(6): # hoa trắng li ti
    b=top+e1*(-.012+.012*(i%3))+e2*(-.02+.020*(i//3)); tip=b+np.array([(i%3-1)*.020-.010,(i//3)*.016,.105+.014*((i*7)%4)]); tube(smoothp([b,b*.4+tip*.6+[.003,0,0],tip],8),.0013,5,GOURD,'#6d7e3c',CH)
    for j in range(8):
        a_=j*2.4; c=tip+np.array([math.cos(a_),math.sin(a_),0])*.0125*math.sqrt(j/8)+[0,0,.006*(1-j/8)]; tube([tip-[0,0,.014],c],.0006,4,GOURD,'#7d8c4a',CH); V=[c+[0,0,.0012]]
        for m_ in range(10): r_=.0062 if m_%2==0 else .0026; an=m_*.6283+j; V.append(c+np.array([math.cos(an)*r_,math.sin(an)*r_,.0022 if m_%2==0 else 0]))
        F=[(0,1+m_,1+(m_+1)%10) for m_ in range(10)]; nn=len(V); add(np.concatenate([np.array(V),np.array(V)-[0,0,.0008]]),F+[tuple(q+nn for q in f_[::-1]) for f_ in F],TAS,'#efe9da',CH); ball(c+[0,0,.0014],(.0016,)*3,(0,0,0),TAS,'#d6a93a',CH,0,5,7,0)
for i in range(16): a_=i*2.4; r_=.021*math.sqrt(i/16); ball(top+e1*(.028+math.cos(a_)*r_)+e2*(.082+math.sin(a_)*r_*.5)+ax*(.018+.010*((i*5)%3)/2),(.0064,)*3,(0,0,0),GOURD,'#a3281c',CH,0,8,10,0)
for x,y,rr_,h,lx in ((-.052,.012,.0215,.125,-.02),(-.030,-.040,.0165,.105,.03)): lat(top+e1*x+e2*y,[(rr_,-.05),(rr_,h*.45),(rr_*1.07,h*.47),(rr_*1.07,h*.51),(rr_,h*.53),(rr_,h-.002),(rr_*.97,h),(rr_*.78,h),(rr_*.76,h-.03),(.0005,h-.032)],GOURD,'#b8a266',CH,22,(lx,.1,1.))
# ---- quai gùi
both=[TB,SB]
for s in (1,-1):
    A=bk(math.radians(90+s*-58) if 0 else (math.radians(270-52) if s<0 else math.radians(270+52)),br(.93)+.004,TH_*.93); zq=[1.352,1.30,1.24,1.18]
    top_=[]
    for y_ in (.040,.018,-.006,-.032): r=TB.ray_cast(Vector((s*.076,y_,1.6)),Vector((0,0,-1)),1); top_.append(np.array(r[0])+[0,0,.004])
    fr_=[onf(s*x,z,.004) for x,z in ((.084,1.300),(.092,1.255),(.100,1.210),(.108,1.172))]; sd=[]
    for a_ in (35,60,85,112): d_=np.array([s*math.sin(math.radians(a_)),-math.cos(math.radians(a_)),0]); c_=np.array([0,-.035,1.150-.0006*(a_-35)]); r=TB.ray_cast(Vector(c_+d_*.135),Vector(-d_),.2); sd.append((np.array(r[0]) if r[0] else c_+d_*.10)+d_*.004)
    Bq=bk(math.radians(270+s*62),br(.42)+.004,TH_*.42); path=smoothp([A,A*.45+top_[0]*.55+[0,0,.012]]+top_+fr_+sd[1:]+[Bq],64)
    for _ in range(8): path[1:-1]=(path[:-2]+2*path[1:-1]+path[2:])/4
    nr=[]
    for i,p_ in enumerate(path):
        r=TB.find_nearest(Vector(p_)); nn=np.array(r[1]); d_=(p_-np.array(r[0]))@nn; nr.append(nn)
        if d_<.0040: path[i]=p_+nn*(.0040-d_)
    nr=np.array(nr)
    for _ in range(12): nr[1:-1]=(nr[:-2]+nr[1:-1]+nr[2:])/3
    nr/=np.linalg.norm(nr,axis=1)[:,None]; strap(path,.0098,.0026,nr,None,'#8a6a3e',False); L=np.linspace(0,1,64)
    for sd_ in (1,-1): t,n_,b_=frames(path,nr); rope(path+b_*sd_*.0088+n_*.0012,.0024,None,'#a07c48')
grp('props')
