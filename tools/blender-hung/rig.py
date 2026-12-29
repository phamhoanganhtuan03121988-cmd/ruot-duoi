# khung xương Lan và trọng số theo công thức (x trái nhân vật = +, y trước = -)
import numpy as np
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
J={'hips':(0,0,.92),'spine':(0,0,1.0),'chest':(0,-.01,1.20),'head':(0,-.005,1.47)}
for s,k in ((1,'L'),(-1,'R')): J.update({'u'+k:(s*.186,.020,1.372),'f'+k:(s*.326,.030,1.105),'h'+k:(s*.398,-.010,.880),'t'+k:(s*.095,0,.89),'k'+k:(s*.128,.004,.470),'a'+k:(s*.124,.032,.095)})
J.update({'sFL':(.085,-.04,1.0),'sFR':(-.085,-.04,1.0),'sBL':(.085,.02,1.0),'sBR':(-.085,.02,1.0),'sash':(.110,.070,1.055),'sash2':(.140,.180,.84),'bag':(0,.05,1.0)})
PC=np.array([(0,.022,1.822),(0,.040,1.872),(0,.098,1.900),(0,.178,1.880),(0,.250,1.825),(0,.305,1.750),(0,.340,1.665),(0,.355,1.575)]); PT=[tuple(PC[i]) for i in (0,2,3,4,5,6)]
for i,p in enumerate(PT): J[f'p{i}']=p
BN=list(J)+['eyeR','eyeL']; bi={n:i for i,n in enumerate(BN)}
def bw(P): # thân, tay, chân
    P=np.atleast_2d(np.asarray(P,float)); W=np.zeros((len(P),len(BN))); z=P[:,2]; ax=abs(P[:,0]); L=P[:,0]>=0
    S,E,H=[np.array(J[k]) for k in ('uL','fL','hL')]; q=P*np.where(L,1,-1)[:,None]*np.array([1,0,0])+P*np.array([0,1,1]); d=(E-S)/np.linalg.norm(E-S); t=(q-S)@d; d2=(H-E)/np.linalg.norm(H-E); t2=(q-E)@d2; t3=(q-H)@d2
    side=ss(.02,.075,ax-np.interp(z,[.7,1.0,1.2,1.30,1.40],[.20,.16,.150,.130,.125])); arm=np.where(z>.66,np.maximum(ss(-.035,.055,t)*side,(ax>.255)*(z>.95)*1.),0); arm=np.where((z<=1.02)&(ax>.26)&(z>.66),1,arm); fo=ss(-.035,.035,t2); ha=ss(-.018,.018,t3)
    ch=ss(1.10,1.20,z); hp=ss(1.06,.97,z); sp=1-ch-hp; leg=ss(.95,.80,z); kn=ss(.52,.40,z); an=ss(.115,.080,z)
    for i in range(len(P)):
        k='L' if L[i] else 'R'; a=arm[i]; b=1-a
        W[i,bi['u'+k]]+=a*(1-fo[i]); W[i,bi['f'+k]]+=a*fo[i]*(1-ha[i]); W[i,bi['h'+k]]+=a*fo[i]*ha[i]
        W[i,bi['chest']]+=b*ch[i]; W[i,bi['spine']]+=b*max(0,sp[i]); lg=leg[i]; W[i,bi['hips']]+=b*hp[i]*(1-lg); W[i,bi['t'+k]]+=b*hp[i]*lg*(1-kn[i]); W[i,bi['k'+k]]+=b*hp[i]*lg*kn[i]*(1-an[i]); W[i,bi['a'+k]]+=b*hp[i]*lg*kn[i]*an[i]
    return W/np.maximum(W.sum(1),1e-9)[:,None]
def skw(P,th): # tà váy: th=0 trước, pi sau, + bên trái nhân vật
    W=np.zeros((len(P),len(BN))); z=P[:,2]; k=ss(1.06,.88,z); l=ss(-.35,.35,np.sin(th)); f=ss(-.45,.55,np.cos(th))
    for n,w in (('sFL',l*f),('sFR',(1-l)*f),('sBL',l*(1-f)),('sBR',(1-l)*(1-f))): W[:,bi[n]]=w*k
    W[:,bi['hips']]=1-k; return W
