# màu và hoa văn của Hùng Hổ
def line(v,v0,w): return ss(w,w*.5,abs(v-v0))
def mktile(S_=512): # ô hoa văn dây mây cuốn, lặp được hai chiều
    pts=[]; seg=lambda P_,w0,w1:pts.extend([(x,y,w0+(w1-w0)*i/(len(P_)-1)) for i,(x,y) in enumerate(P_)])
    for k_ in (0,1):
        oy=.25+.5*k_; ox=.25*k_
        seg([(t+ox,oy+.085*math.sin(t*6.2832)) for t in np.linspace(0,1,120)],.022,.022)
        for cx,cy,sg in ((.25,-.015,1),(.75,.015,-1)):
            seg([(ox+cx+sg*(.012+.128*(1-q)**.9)*math.cos(q*11.5+1.2),oy+cy+sg*(.012+.128*(1-q)**.9)*math.sin(q*11.5+1.2)) for q in np.linspace(0,1,130)],.024,.013)
            for a0,l_ in ((2.3,.13),(3.0,.11),(.2,.10)): seg([(ox+cx+sg*(.15*math.cos(a0)+l_*q*math.cos(a0+.9*q)),oy+cy+sg*(.15*math.sin(a0)*.8+l_*q*math.sin(a0+.9*q)*.7)) for q in np.linspace(0,1,24)],.026,.004)
    y,x=np.mgrid[0:S_,0:S_]/S_; o_=np.full((S_,S_),9.)
    for X,Y,W in pts:
        i0=int((Y-.05)*S_); i1=int((Y+.05)*S_)+1; j0=int((X-.05)*S_); j1=int((X+.05)*S_)+1; I=np.arange(i0,i1); J_=np.arange(j0,j1); d=np.hypot(I[:,None]/S_-Y,J_[None]/S_-X)/W; ix=np.ix_(I%S_,J_%S_); o_[ix]=np.minimum(o_[ix],d)
    return np.sqrt(np.clip(1-o_**2,0,1))
TILE=mktile()[...,None].repeat(3,2); TILE=np.concatenate([np.concatenate([TILE,TILE[:,:8]],1),np.concatenate([TILE[:8],TILE[:8,:8]],1)],0)
def scroll(u,v,f=1.): return samp(TILE,((u*f)%1)*512+1.5*0,((v*f)%1)*512)[...,0]
o=D['shirt']; P=bake(o,SZ,'pos'); kd=bake(o,SZ,'@kd'); c=bake(o,SZ,'@col').astype(float); ao=bake(o,SZ,'ao',.08,48)[...,:1]; K,bad=kinds(kd); K=np.where(bad,10,K); u,v=kd[...,1],kd[...,2]; cl,w=linen(P,c,.36,540); c=cl*(1+.16*fbm(P,8,3))[...,None]; h=w*.9
c=mixc(c,c*np.array([.62,.55,.55]),.5*ss(.1,.7,fbm(P,5,3,40))); GT=A3('#b8893c')
m=K==19; ed=np.minimum(u,1-u)*.17; e2=np.minimum(ed,v); fr=np.maximum(line(e2,.012,.0016),line(e2,.019,.0010)); cw_=ss(.25,.6,scroll(u*1.25+.1,v*7.2,1.))*(ed>.028)*(v>.028)*ss(.175,.165,v); g_=m*np.maximum(fr*(v<.40),cw_); c=mixc(c,GT*(1+.30*ns(P,1100))[...,None],g_*(.72+.28*ns(P,500))*.92); h=h+1.4*g_
m=(K==11); g_=m*np.maximum(line(v,.012,.0014),line(v,.020,.001)); c=mixc(c,GT*.8,g_*.7); c=c*(.46+.54*ao); fin(o,'shirt',c,h,.92,.11)
o=D['pants']; P=bake(o,SZ,'pos'); kd=bake(o,SZ,'@kd'); c=bake(o,SZ,'@col').astype(float); ao=bake(o,SZ,'ao',.08,48)[...,:1]; K,bad=kinds(kd); cl,w=linen(P,c,.34,520); n1=fbm(P,24,4); cr=abs(ns(P,60,3)); L_=(K==16)|(K==17); lc_=c*(1+.34*n1+.14*ns(P,240))[...,None]; lc_=mixc(lc_,'#8a5c3c',.40*ss(.2,.7,n1)+.20*ss(.05,.0,cr)*ss(0,.5,n1)); lc_=mixc(lc_,'#1e130d',.4*ss(0,-.7,n1)); c=np.where(L_[...,None],lc_,cl*(1+.14*fbm(P,8,3))[...,None]); h=np.where(L_,.9*fbm(P,140,3)-ss(.08,0,cr)*.8,w*.9); c=mixc(c,'#6d5b45',.55*L_*ss(.10,.0,P[...,2])*ss(-.2,.6,fbm(P,12,3,8))); c=c*(.46+.54*ao); fin(o,'pants',c,h,.90,.12)
o=D['body']; S2=SZ//2; P=bake(o,S2,'pos'); ao=bake(o,S2,'ao',.04,48)[...,:1]; c=np.ones(P.shape)*SK*np.array([.96,.93,.88])*(1+.05*fbm(P,30)+.025*ns(P,300))[...,None]; c=mixc(c,SK*np.array([1.02,.68,.58]),.30*ss(.82,.74,P[...,2])*(P[...,2]>.6)); c=c*(.60+.40*ao); fin(o,'body',c,.3*ns(P,230),.55,.06,.1,sz=S2)
o=D['props']; P=bake(o,SZ,'pos'); N=bake(o,SZ,'nrm'); kd=bake(o,SZ,'@kd'); c=bake(o,SZ,'@col').astype(float); ao=bake(o,SZ,'ao',.05,48)[...,:1]; K,bad=kinds(kd); K=np.where(bad,-1,K); u,v=kd[...,1],kd[...,2]; n1=fbm(P,22,4); n2=ns(P,240); n3=fbm(P,70,3,7); cr=abs(ns(P,60,3)); h=np.zeros(K.shape); wear=np.zeros(K.shape)
m=K==0; c=np.where(m[...,None],c*(1+.34*n1+.14*n2)[...,None],c); c=mixc(c,'#8a5c3c',m*(.40*ss(.25,.75,n1)+.30*ss(.05,.0,cr)*ss(.0,.5,n1))); c=mixc(c,'#1e130d',m*.4*ss(.0,-.7,n1)); h+=m*(.8*fbm(P,150,3)-ss(.08,.0,cr))
# lá giáp: viền đồng sáng, đinh tán, gỉ
m=K==22; x=(u-.5)*2; y=(v-.5)*2; ed=np.minimum(1-abs(x),np.where(y>.42,1.0-y-.30*np.clip((abs(x)-.30)/.7,0,1)**1.6*1.9,1-abs(y))); e=ss(.30,.14,ed); riv=np.maximum(ss(.17,.10,np.hypot((x)*.75,y-.52)),ss(.14,.08,np.hypot((abs(x)-.55)*.75,y+.55))); c=np.where(m[...,None],c*(1+.30*n3+.12*n2)[...,None],c); c=mixc(c,'#c0975a',m*(e*.72*(.7+.3*n2)+riv*.85)); c=mixc(c,'#3a2a1b',m*(.32*ss(.05,-.6,n1)+.30*ss(.42,.32,ed)*ss(.20,.30,ed))); h+=m*(e*1.6+riv*2.4+.35*n3); wear+=m*(e*.5+riv*.5)
# đồng chạm nổi
m=K==23; s_=ss(.12,.62,scroll(u,v,1.75)); c=np.where(m[...,None],c*(1+.26*n3+.10*n2)[...,None]*.95,c); c=mixc(c,'#c79f5e',m*s_*(.80+.15*n2)); c=mixc(c,'#3a2a1b',m*(1-s_)*.32*ss(.35,-.5,n1)); c=mixc(c,'#4f6a55',m*(1-s_)*.35*ss(.25,.7,fbm(P,16,4,21))); h+=m*(s_*4.2+.3*n3); wear+=m*s_*.6
m=K==25; rr_=v; pt=.5+.5*np.cos(u*6.2832*12); ro=np.maximum(ss(.35,.8,pt)*ss(.014,.020,rr_)*ss(.040,.034,rr_),np.maximum(line(rr_,.0095,.0022),line(rr_,.045,.0018))); c=np.where(m[...,None],c*(1+.25*n3)[...,None]*.8,c); c=mixc(c,'#c0975a',m*ro*.7); c=mixc(c,'#2c2015',m*(1-ro)*.4*ss(.3,-.5,n1)); h+=m*(ro*3.5+.3*n3); wear+=m*ro*.5
# viền tà giáp: dải xanh đồng giữa hai đường vàng
m=(K==24)&(u>-1); d_=np.minimum(u,v); bd_=ss(.030,.028,d_)*ss(.006,.008,d_); g_=np.maximum(line(d_,.0065,.0016),line(d_,.030,.0016)); along=np.where(u<v,v,u); ky=ss(.10,.05,abs(abs(((along*38)%1)-.5)*1.4-(d_-.018)/.0085*.5-.35))*bd_; c=np.where(m[...,None],c*(1+.3*n1)[...,None],c); c=mixc(c,'#4c6150',m*bd_*.80); c=mixc(c,'#c0975a',m*np.maximum(g_,ky*.9)); h+=m*(g_*2.5+ky*2.2); wear+=m*np.maximum(g_,ky)*.6
m=K==4; c=np.where(m[...,None],c*(1+.20*n3+.10*n2)[...,None],c); c=mixc(c,'#3d2b18',m*.50*ss(.05,-.6,n1)); h+=m*.4*n3
for kk in (1,20): m=K==kk; c=np.where(m[...,None],c*(1+.25*ns(P*[1,1,.4],620))[...,None],c)
m=K==3; c=np.where(m[...,None],c*1.1,c)
c=c*(.46+.54*ao)*1.12
met=(K==22)|(K==23)|(K==25)|(K==4)|((K==24)&(u>-1)); fin(o,'props',c,h,.62,.18)
r=np.select([K==0,K==22,K==23,K==24,K==4,K==3],[.60-.12*ss(-.2,.6,n1),.56-.14*wear+.10*n3,.54-.14*wear+.08*n3,.58,.46+.10*n3,.2],.88); mt=np.where(met,.40+.18*wear,0)*np.where(K==24,.6,1); im=toimg('props_r',np.stack([r*0+1,np.clip(r,.2,1),np.clip(mt,0,1)],-1),False); save('props_r',im,85)
