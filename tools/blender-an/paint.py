# màu và vân của áo, quần, da, phụ kiện An Rừng
def tri(x): return abs((x%1)-.5)*2 # 0..1
def zig(u,v,n,v0,v1,w=.10): # nét thêu răng cưa giữa v0..v1
    t=(v-v0)/(v1-v0); return ss(w*1.6,w*.7,abs(t-tri(u*n)))*(t>-.05)*(t<1.05)
def line(v,v0,w): return ss(w,w*.5,abs(v-v0))
def emb(u,v,n): # dải thêu: hai đường viền + răng cưa đôi + chấm thoi
    m=np.maximum(line(v,.010,.0012),line(v,.046,.0012)); m=np.maximum(m,zig(u,v,n,.014,.042)); m=np.maximum(m,zig(u+.5/n,v,n,.020,.036,.12)*.8); du=(u*n%1)-.5; return np.maximum(m,ss(.9,.5,abs(du)*9+abs(v-.028)/.0045)*.9)
GT=A3('#b08d42')
def thread(P,c,m): return mixc(c,GT*(1+.30*ns(P,1100))[...,None],m*(.72+.28*ns(P,500))*.92)
o=D['shirt']; P=bake(o,SZ,'pos'); kd=bake(o,SZ,'@kd'); c=bake(o,SZ,'@col').astype(float); ao=bake(o,SZ,'ao',.08,48)[...,:1]; K,bad=kinds(kd); K=np.where(bad,10,K); u,v=kd[...,1],kd[...,2]; cl,w=linen(P,c,.40,560); c=cl*(1+.16*fbm(P,7,3))[...,None]; h=w*.9
c=mixc(c,c*np.array([.72,.80,.62]),.5*ss(.1,.7,fbm(P,5,3,40))); c=mixc(c,c*np.array([1.25,1.18,1.0]),.35*ss(.2,.7,fbm(P,9,3,60)))
m=emb(u,v,11.)*(K==11)*ss(.0,.006,v); m=np.maximum(m,emb(u,v*1.15,15.)*(K==12)*(v>.002)); c=thread(P,c,m); h=h+1.4*m
m=K==13; h=np.where(m,ns(P,600),h); c=c*(.50+.50*ao); fin(o,'shirt',c,h,.92,.11)
o=D['pants']; P=bake(o,SZ,'pos'); kd=bake(o,SZ,'@kd'); c=bake(o,SZ,'@col').astype(float); ao=bake(o,SZ,'ao',.08,48)[...,:1]; K,bad=kinds(kd); cl,w=linen(P,c,.34,520); m=K==17; c=np.where(m[...,None],c*(1+.25*ns(P*[1,1,.3],500)+.2*fbm(P,60))[...,None],cl*(1+.14*fbm(P,8,3))[...,None]); h=np.where(m,.8*ns(P,420),w*.9); c=mixc(c,c*np.array([1.5,1.4,1.2]),.30*ss(.25,.8,fbm(P,18,3,9))); c=c*(.48+.52*ao); fin(o,'pants',c,h,.94,.11)
o=D['body']; S2=SZ//2; P=bake(o,S2,'pos'); ao=bake(o,S2,'ao',.04,48)[...,:1]; c=np.ones(P.shape)*SK*np.array([.96,.92,.86])*(1+.05*fbm(P,30)+.025*ns(P,300))[...,None]; c=mixc(c,SK*np.array([1.02,.68,.58]),.30*ss(.82,.74,P[...,2])*(P[...,2]>.6)); c=c*(.60+.40*ao); fin(o,'body',c,.3*ns(P,230),.55,.06,.1,sz=S2)
o=D['props']; P=bake(o,SZ,'pos'); kd=bake(o,SZ,'@kd'); c=bake(o,SZ,'@col').astype(float); ao=bake(o,SZ,'ao',.05,48)[...,:1]; K,bad=kinds(kd); K=np.where(bad,-1,K); u,v=kd[...,1],kd[...,2]; n1=fbm(P,22,4); n2=ns(P,240); cr=abs(ns(P,60,3)); h=np.zeros(K.shape)
m=K==0; c=np.where(m[...,None],c*(1+.34*n1+.14*n2)[...,None],c); c=mixc(c,'#9a6038',m*(.42*ss(.25,.75,n1)+.30*ss(.05,.0,cr)*ss(.0,.5,n1))); c=mixc(c,'#24130b',m*.4*ss(.0,-.7,n1)); h+=m*(.8*fbm(P,150,3)-ss(.08,.0,cr))
# gùi: nan đan xương cá
m=K==2; gu=u*46; gv=v*17; i_=np.floor(gu); k_=np.floor(gv+i_*.5); fu_=gu-i_; fv_=(gv+i_*.5)-k_; hz=((i_+k_)%2)<1; A_=np.where(hz,fv_,fu_); B_=np.where(hz,fu_,fv_); dg=(gu+gv)*.5; d1=gu*.5+gv*.5; d2=gu*.5-gv*.5; s1=np.floor(d1); s2=np.floor(d2); f1=d1-s1; f2=d2-s2; over=((s1+s2)%2)<1; e1_=1-(abs(f1-.5)*2)**4; e2_=1-(abs(f2-.5)*2)**4; bul=np.where(over,e1_*np.sqrt(np.clip(np.sin(np.pi*f2),0,1)),e2_*np.sqrt(np.clip(np.sin(np.pi*f1),0,1)))
tn=np.where(over,ns(np.stack([s1*3.1,s2*0+1,f2*0],-1),1.),ns(np.stack([s2*2.7,s1*0+9,f1*0],-1),1.)); fib=np.where(over,np.sin(f1*38+tn*9),np.sin(f2*38+tn*9)); wc=A3('#957143')*(1+.32*tn+.10*fib+.14*fbm(P,30))[...,None]; wc=wc*(.30+.70*np.clip(bul,0,1)**.7)[...,None]; wc=mixc(wc,'#5d3e1e',.35*ss(.15,.7,fbm(P,14,3,5))); c=np.where(m[...,None],wc,c); h+=m*(bul*3.2+.2*fib)
# khăn trùm và vải: vân lanh
for kk,am in ((10,.36),(14,.36),(19,.34)): m=K==kk; cl,w=linen(P,c,am,560); c=np.where(m[...,None],cl*(1+.14*fbm(P,9,3))[...,None],c); h+=m*w*.9
m=(K==14)&(c[...,0]>2.2*c[...,1]); c=thread(P,c,m*np.maximum(line(v,.150,.0016),np.maximum(line(v,.172,.0016),zig(u/.12,v,14.,.154,.168)))*.8)
m=K==1; c=np.where(m[...,None],c*(1+.28*ns(P*[1,1,.4],620)+.16*fbm(P,50))[...,None],c); h+=m*.8*ns(P,520)
m=K==18; vein=np.maximum(line(u,.5,.035),ss(.88,.97,np.sin((v*9+abs(u-.5)*2.6)*6.283))*.5); c=np.where(m[...,None],c*(1+.22*fbm(P,60,3))[...,None],c); c=mixc(c,'#a9c46a',m*vein*.55); c=mixc(c,'#8aa838',m*.35*ss(.6,1,v)); h+=m*(-vein*1.2)
m=K==3; c=np.where(m[...,None],c*(1+.10*ns(P*[1,1,.12],420)+.12*n1)[...,None],c)
m=K==20; c=np.where(m[...,None],c*(1+.18*ns(P*[1,1,.2],700))[...,None],c)
c=c*(.42+.58*ao); fin(o,'props',c,h,.62,.16)
r=np.select([K==0,K==2,K==3,K==4,K==18],[.58-.12*ss(-.2,.6,n1),.62,.42,.38,.50],.90); mt=(K==4)*.85; im=toimg('props_r',np.stack([r*0+1,r,mt],-1),False); save('props_r',im,85)
