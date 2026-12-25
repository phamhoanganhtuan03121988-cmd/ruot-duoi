# Mốc 6 biểu cảm, đo trên ảnh phóng 3 lần (ô 220px, góc 150,140): X,Y. Trái/phải theo người xem.
import numpy as np
ZS=3772.; ZX,ZY=338.5,222.
NAMES=['neutral','happy','surprise','angry','worry','tired']
E_=[ # mày trái (ngoài, giữa, trong) | mày phải (trong, giữa, ngoài) | mắt trái (ngoài, trên, trong, dưới) | mắt phải (trong, trên, ngoài, dưới) | tròng trái, phải | mũi, cánh trái, phải | miệng: mép trái, phải, môi trên, môi dưới, viền trong trên, viền trong dưới | cằm
 dict(bl=[(133,170),(195,146),(298,182)],br=[(372,182),(470,146),(530,172)],el=[(168,205),(218,192),(268,240),(225,246)],er=[(398,240),(450,190),(500,205),(445,246)],ir=[(222,222),(455,222)],n=[(337,382),(275,365),(400,365)],m=[(247,443),(428,440),(337,428),(337,475)],op=None,c=(337,600)),
 dict(bl=[(130,146),(196,95),(297,117)],br=[(379,117),(474,91),(537,146)],el=[(173,204),(220,189),(270,224),(222,221)],er=[(400,224),(452,188),(505,204),(450,220)],ir=[(225,207),(450,206)],n=[(340,355),(270,335),(410,335)],m=[(212,398),(463,397),(337,392),(337,500)],op=(409,472),c=(337,605)),
 dict(bl=[(130,135),(185,84),(292,115)],br=[(372,105),(465,58),(532,125)],el=[(165,195),(215,162),(270,215),(220,233)],er=[(395,212),(448,160),(502,195),(450,232)],ir=[(225,202),(448,200)],n=[(332,360),(272,340),(392,340)],m=[(275,468),(398,468),(335,403),(335,517)],op=(428,483),c=(335,622)),
 dict(bl=[(133,185),(200,178),(305,232)],br=[(375,232),(470,186),(540,185)],el=[(170,232),(222,226),(272,265),(228,270)],er=[(402,265),(452,226),(505,230),(446,270)],ir=[(228,245),(450,245)],n=[(337,410),(275,392),(400,392)],m=[(247,465),(433,460),(337,450),(337,500)],op=None,c=(337,618)),
 dict(bl=[(140,172),(220,143),(302,132)],br=[(378,130),(460,143),(535,175)],el=[(173,220),(225,197),(275,240),(230,245)],er=[(402,240),(450,195),(505,220),(450,245)],ir=[(230,221),(450,220)],n=[(343,382),(277,362),(408,362)],m=[(262,477),(423,474),(343,428),(343,500)],op=(452,474),c=(343,608)),
 dict(bl=[(145,175),(225,143),(305,117)],br=[(372,115),(460,140),(535,175)],el=[(175,225),(228,208),(280,230),(230,241)],er=[(405,230),(455,207),(510,225),(455,241)],ir=[(232,223),(452,223)],n=[(340,368),(280,350),(402,350)],m=[(272,477),(418,474),(343,413),(343,500)],op=(437,468),c=(343,612)),
]
LZ=lambda X,Y:(338.5+.1215*(X-604.8)/.21633,222.+.14075*(Y-528)/.21633)
LN=dict(bl=[LZ(250,392),LZ(350,383),LZ(518,432)],br=[LZ(690,432),LZ(860,383),LZ(955,392)],el=[LZ(294,508),LZ(384,488),LZ(487,566),LZ(400,570)],er=[LZ(715,566),LZ(820,488),LZ(906,508),LZ(806,570)],n=[LZ(605,770),LZ(515,742),LZ(692,742)],m=[LZ(456,880),LZ(748,880),LZ(604,857),LZ(604,952)],c=LZ(605,1118))
T_0=E_[0]; dv0=LN['m'][0][1]-T_0['m'][0][1]
def mv(k,a,e): q=np.array(a,float); return (q+np.array(LN[k],float)-np.array(T_0[k],float)).tolist()
E_=[{**{k:mv(k,d[k],i) for k in ('bl','br','el','er','n','m','c')},'ir':d['ir'],'op':None if d['op'] is None else tuple(v+dv0 for v in d['op'])} for i,d in enumerate(E_)]
o0=((T_0['ir'][0][0]+T_0['ir'][1][0])/2-ZX,0)
for d in E_: # ảnh Lan đo từ tâm mặt, bù độ lệch ô của Tí
    for k in ('bl','br','el','er','n','m'): d[k]=[(x+o0[0],y) for x,y in d[k]]
    d['c']=(d['c'][0]+o0[0],d['c'][1])
for i_,dy_ in ((1,6),(4,14),(5,9)):
    for k in ('el','er'): p_=list(E_[i_][k]); p_[1]=(p_[1][0],p_[1][1]-dy_); E_[i_][k]=p_
def off(e): i=E_[e]['ir']; return ((i[0][0]+i[1][0])/2-ZX,(i[0][1]+i[1][1])/2-ZY) # độ xê dịch cả khuôn mặt trong ô
K_=816./ZS # -> điểm ảnh của ảnh mẫu lớn: u quanh 0, v
def px(p,e): o=off(e); p=np.atleast_2d(np.array(p,float)); return np.stack([(p[:,0]-o[0]-ZX)*K_,171.4+(p[:,1]-o[1]-ZY)*K_],1)
def lid(O,T,I,B,ts=(.22,.5,.78)): # viền mí: 2 khoé + 3 điểm trên + 3 điểm dưới (đi từ O tới I)
    O,T,I,B=[np.array(p,float) for p in (O,T,I,B)]; d=I-O; out=[O,I]
    for Q in (T,B):
        tq=np.clip((Q-O)@d/(d@d),.3,.7); hq=(Q-(O+d*tq)); k=lambda t:np.interp(t,[0,tq,1],[0,.5,1])
        for t in ts: s=k(t); out.append(O+d*t+hq*(4*s*(1-s))**.75)
    return np.array(out)
def lids(e): # hai mắt đối xứng
    l=E_[e]['el']; r=E_[e]['er']; a=px(lid(l[0],l[1],l[2],l[3]),e); b=px(lid(r[2],r[1],r[0],r[3]),e); m=(a+b*[-1,1])/2; m[0]+=[1.2,1.0]; m[1]+=[0,-.9]; m[2:5]+=[.5,1.1 if e!=2 else .2]; m[5]+=[.8,0]; return m,m*[-1,1]
def feats(e):
    d=E_[e]; A=np.concatenate([px(d[k],e) for k in ('bl','br','n','m')]+[px(d['c'],e)]); M=A[[5,4,3,2,1,0,6,8,7,10,9,11,12,13]]*[-1,1]; k=.5 if e else .5; return A*k+M*(1-k)
def inner(e): # nửa bề ngang, mép v, trên/dưới của khe miệng
    d=E_[e]; F=feats(e); a,b=F[9],F[10]; o=off(e); vv=lambda y:171.4+(y-o[1]-ZY)*K_
    ln=(a[1]+b[1])/2; return a,b,(vv(d['op'][0]) if d['op'] else None),(vv(d['op'][1]) if d['op'] else None)
def mouth(e,X,Y): # khoảng cách vào trong khe miệng mở (điểm ảnh phóng), âm = ngoài
    d=E_[e]
    if not d['op']: return np.full(np.shape(X),-99.)
    a,b=d['m'][0],d['m'][1]; s=np.clip((X-a[0])/(b[0]-a[0]),0,1); ln=a[1]+(b[1]-a[1])*s; mid=(a[1]+b[1])/2; q=(4*s*(1-s))**.62; return np.minimum(Y-(ln+(d['op'][0]-mid)*q),(ln+(d['op'][1]-mid)*q)-Y)*np.where((X>a[0])&(X<b[0]),1,99)-np.where((X>a[0])&(X<b[0]),0,99)

def lidcurve(e,ts): # đường mí mịn của mắt bên trái người xem: (trên, dưới), t từ đuôi mắt vào trong
    l=E_[e]['el']; r=E_[e]['er']; ts=np.asarray(ts,float); a=px(lid(l[0],l[1],l[2],l[3],ts),e); b=px(lid(r[2],r[1],r[0],r[3],ts),e); m=(a+b*[-1,1])/2; n=len(ts); bl=(4*ts*(1-ts))[:,None]; en=(1-ts)[:,None]*np.array([1.2,.8])+ts[:,None]*np.array([0,-.7])
    return m[2:2+n]+en+bl*np.array([0,.9 if e!=2 else .1]),m[2+n:]+en
