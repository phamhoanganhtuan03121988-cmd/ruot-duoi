from lib import *
def eyetex(S=512,iris='#2a160c',mid='#5a361c',R=.46):
    y,x=np.mgrid[0:S,0:S]; u=(x/S-.5)*2; v=(y/S-.5)*2; r=np.hypot(u,v); an=np.arctan2(v,u); c=np.ones((S,S,3))*np.array(srgb('#ddd2c8')); c=mixc(c,'#b98a76',ss(.50,.95,r)*.75)
    ray=.5+.5*np.sin(an*57+np.sin(an*23)*2); i=ss(R+.012,R-.030,r); base=np.ones((S,S,3))*np.array(srgb(iris)); base=mixc(base,mid,(ss(R*.42,R*.75,r)*ss(R,R*.70,r))*(.45+.55*ray)*(.45+.55*ss(.15,-.35,v))); base=mixc(base,'#0c0503',ss(R*.76,R*.97,r)); base=mixc(base,'#040201',ss(R*.47,R*.40,r))
    c=c*(1-i[...,None])+base*i[...,None]; c*=(1-.62*ss(.02,.36,v))[...,None]
    c=mixc(c,(1,1,1),ss(.070,.045,np.hypot(u+.13,v-.12))*.92); return mixc(c,(.75,.62,.5),ss(.13,.03,np.hypot((u-.12)*.8,v+.20))*.22)
def paint_head(o,S,skin,hair,HS,EY,lip='#b0604c',fem=0,brow=1.0,stub=0):
    pv=np.array([0,-.012,1.470]); P=bake(o,S,'pos'); q=pv+(P-pv)/HS; x,y,z=q[...,0],q[...,1],q[...,2]; ax=abs(x); fr=ss(-.07,-.11,y); sk=np.array(srgb(skin)); c=np.ones((S,S,3))*sk
    c*=(1+.05*fbm(q,40)+.035*ns(q,900)+.03*ns(q,420,5))[...,None]
    c=mixc(c,sk*np.array([1.05,.62,.55]),.42*G(np.hypot(ax-.055,(z-1.588)*1.1),.026)*fr); c=mixc(c,sk*np.array([1.05,.60,.52]),.40*G(np.hypot(ax*1.2,z-1.590),.018)*ss(-.13,-.15,y))
    c=mixc(c,sk*np.array([1.0,.58,.50]),.45*ss(.090,.105,ax)*(z>1.55)); c=mixc(c,sk*np.array([1.0,.7,.62]),.18*G(z-1.49,.02)*G(ax,.03)*fr)
    # mí, quầng, viền mi
    d=np.hypot((ax-.0407)/.0285,(z-1.632)/.0175); c=mixc(c,sk*np.array([.62,.40,.34]),.38*ss(1.5,.9,d)*ss(1.622,1.640,z)*fr); c=mixc(c,sk*np.array([.75,.52,.46]),.22*ss(1.5,1.0,d)*ss(1.628,1.612,z)*fr)
    # môi
    zm=1.5452+.0068*ss(.008,.036,ax); w=ss(.0385,.028,ax); up=.0072*(1-(ax/.0385)**2)*(1-.20*G(ax,.006)); lo=.0098*np.sqrt(np.clip(1-(ax/.036)**2,0,1)); m=np.where(z>zm,ss(up,up-.0022,z-zm),ss(lo,lo-.003,zm-z))*w*ss(-.115,-.125,y); c=mixc(c,lip,m*(.80 if fem else .66)); c=mixc(c,'#4a1c16',.70*G(z-zm,.0011)*ss(.0365,.029,ax)*ss(-.11,-.12,y))
    # lông mày dày, xếch
    t=(ax-.0125)/.056; zb=1.6635+.0120*np.sin(np.clip(t,0,1)*2.0)-.004*np.clip(t,0,1)**2; th=.0092*brow*np.power(np.clip(np.sin(np.clip(t*1.5+.16,0,1)*1.571),0,1),.8)*(1-.78*np.clip(t,0,1)**2.2); hr=.5+.5*np.sin((ax*1.0+(z-zb)*1.3)*2600+8*ns(q,130)); ed=th*(1+.05*(hr-.5)); b=ss(ed,ed-.0018,abs(z-zb))*ss(-.05,.10,t+.25*(z-zb)/.009*.3)*ss(1.03,.90,t)*fr; c=mixc(c,hair,b*(.90+.10*hr))
    # chân tóc
    hl=1.728-.030*ss(.03,.075,ax)+.004*ns(q,120); c=mixc(c,hair,.92*np.maximum(ss(hl-.004,hl+.012,z),0)*(y<.2)); c=mixc(c,hair,.90*ss(.004,.022,y)*ss(1.555,1.575,z)*ss(.104,.094,ax))
    if stub: c=mixc(c,hair,stub*ss(1.56,1.53,z)*fr)
    ao=bake(o,S,'ao',.035,32)[...,:1]; c=c*(.35+.65*ao)*np.array([1,1,1])+c*(1-ao)*np.array([.30,.10,.06]); h=.5*ns(q,420)+.3*ns(q,800,3)
    return c,nmap(h,S,.10)
