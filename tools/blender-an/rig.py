# khung xương Lan và trọng số theo công thức (x trái nhân vật = +, y trước = -)
import numpy as np
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
J={'hips':(0,0,.92),'spine':(0,0,1.0),'chest':(0,-.01,1.18),'head':(0,.0,1.40)}
for s,k in ((1,'L'),(-1,'R')): J.update({'u'+k:(s*.128,.008,1.312),'f'+k:(s*.247,.015,1.062),'h'+k:(s*.316,-.008,.885),'t'+k:(s*.085,0,.89),'k'+k:(s*.105,.010,.460),'a'+k:(s*.118,.032,.090)})
J.update({'sFL':(.07,-.03,.98),'sFR':(-.07,-.03,.98),'sBL':(.07,.0,.98),'sBR':(-.07,.0,.98),'sash':(.085,.030,1.062),'sash2':(.125,.110,.85),'bag':(-.11,-.08,1.06)})
PC=np.array([(-.030,.074,1.462),(-.064,.104,1.425),(-.104,.122,1.370),(-.136,.128,1.300),(-.153,.132,1.225),(-.159,.137,1.150),(-.158,.142,1.080),(-.154,.146,1.020)]); PT=[tuple(PC[i]) for i in (0,2,3,4,5,6)]
for i,p in enumerate(PT): J[f'p{i}']=p
J['k0']=(.004,.110,1.482); J['k1']=(.010,.185,1.462)
BN=list(J)+['eyeR','eyeL']; bi={n:i for i,n in enumerate(BN)}
def bw(P): # thân, tay, chân
    P=np.atleast_2d(np.asarray(P,float)); W=np.zeros((len(P),len(BN))); z=P[:,2]; ax=abs(P[:,0]); L=P[:,0]>=0
    S,E,H=[np.array(J[k]) for k in ('uL','fL','hL')]; q=P*np.where(L,1,-1)[:,None]*np.array([1,0,0])+P*np.array([0,1,1]); d=(E-S)/np.linalg.norm(E-S); t=(q-S)@d; d2=(H-E)/np.linalg.norm(H-E); t2=(q-E)@d2; t3=(q-H)@d2
    side=ss(.02,.075,ax-np.interp(z,[.7,1.0,1.2,1.30,1.36],[.17,.13,.100,.085,.10])); arm=np.where(z>.66,np.maximum(ss(-.035,.055,t)*side,(ax>.20)*(z>.95)*1.),0); arm=np.where((z<=1.02)&(ax>.20)&(z>.66),1,arm); fo=ss(-.035,.035,t2); ha=ss(-.018,.018,t3)
    ch=ss(1.10,1.20,z); hp=ss(1.06,.97,z); sp=1-ch-hp; leg=ss(.95,.80,z); kn=ss(.52,.40,z); an=ss(.115,.080,z)
    for i in range(len(P)):
        k='L' if L[i] else 'R'; a=arm[i]; b=1-a
        W[i,bi['u'+k]]+=a*(1-fo[i]); W[i,bi['f'+k]]+=a*fo[i]*(1-ha[i]); W[i,bi['h'+k]]+=a*fo[i]*ha[i]
        W[i,bi['chest']]+=b*ch[i]; W[i,bi['spine']]+=b*max(0,sp[i]); lg=leg[i]; W[i,bi['hips']]+=b*hp[i]*(1-lg); W[i,bi['t'+k]]+=b*hp[i]*lg*(1-kn[i]); W[i,bi['k'+k]]+=b*hp[i]*lg*kn[i]*(1-an[i]); W[i,bi['a'+k]]+=b*hp[i]*lg*kn[i]*an[i]
    return W/np.maximum(W.sum(1),1e-9)[:,None]
def skw(P,th): # tà váy: th=0 trước, pi sau, + bên trái nhân vật
    W=np.zeros((len(P),len(BN))); z=P[:,2]; k=ss(1.04,.86,z); l=ss(-.35,.35,np.sin(th)); f=ss(-.45,.55,np.cos(th))
    for n,w in (('sFL',l*f),('sFR',(1-l)*f),('sBL',l*(1-f)),('sBR',(1-l)*(1-f))): W[:,bi[n]]=w*k
    W[:,bi['hips']]=1-k; return W
