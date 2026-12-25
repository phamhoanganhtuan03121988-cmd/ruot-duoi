sm3=lambda c:c
# mắt: to hơn chút, đuôi mắt nhướng nhẹ, mí vẫn ôm nhãn cầu
EK=1.20
for n_ in (0,1):
    c=np.array(EY[n_]); sd=np.sign(c[0]); d=h-c; l=np.sqrt((d[:,0]/1.2)**2+d[:,2]**2+(d[:,1]*.6)**2)*SC; w=(ss(25,12.5,l)*(h[:,1]<-.02))[:,None]; c1=c+[0,ER*(EK-1)*.75,0]; q=c1+d*np.array([EK*1.02,EK,EK*1.0]); q[:,2]+=.10*d[:,0]*sd*ss(0,.008,d[:,0]*sd); h+=(q-h)*w; EY[n_]=tuple(c1)
ER*=EK
# bề ngang: thu đều cả khối, cằm thon dần
kx=np.interp(VV(h),[95,120,145,171,200,222,238,262],[1,.95,.93,.93,.915,.885,.865,.865]); w=ss(.018,.048,abs(h[:,0])); sg=np.sign(h[:,0]); X=abs(h[:,0]); sk=.0725; Xi=np.minimum(X,sk); h[:,0]=sg*(Xi*(1+(kx-1)*w)+np.maximum(0,X-sk)*1.25)
# cổ thẳng hơn, vào lòng khăn
h[:,1]-=.034*ss(1.490,1.425,h[:,2])

# ===== nắn theo mốc =====
exec(open('lmk.py',encoding='utf8').read())
from mathutils.bvhtree import BVHTree
PL_=[tuple(p.vertices) for p in HB.data.polygons]; zc=zp(171.4); EYa=[np.array(e) for e in EY]
def warp(H,S,T,anch,win): # H: đỉnh; S->T: mốc (u,v) điểm ảnh; mí trượt trên mặt nhãn cầu
    A=np.array(anch,float); S2=np.concatenate([S,A]); T2=np.concatenate([T,A]); f=lambda r2:np.sqrt(r2+9.); d2=lambda a,b:((a[:,None]-b[None])**2).sum(2); C=np.linalg.solve(-f(d2(S2,S2))-np.eye(len(S2))*.02,T2-S2); P2=np.stack([H[:,0]*SC,VV(H)],1); D=-f(d2(P2,S2))@C; w=win(H,P2)[:,None]; N=H.copy(); N[:,0]+=(D*w)[:,0]/SC; N[:,2]-=(D*w)[:,1]/SC
    for c in EYa: r=np.linalg.norm(H-c,axis=1); q=N-c; l=np.linalg.norm(q,axis=1); k=ss(ER*1.45,ER*1.12,r); k=np.where(l<ER*1.012,1,k); t=np.where(r>ER*.98,np.maximum(r,ER*1.012),r); N=N+(q/np.maximum(l,1e-6)[:,None])*((t-l)*k)[:,None]
    return N
def openlid(H): # đo viền mí thật trên lưới
    bv=BVHTree.FromPolygons(H.tolist(),PL_); out=[]
    for c in EYa:
        us=c[0]*SC+np.arange(-15,15.1,.4); vs=171.4+np.arange(-9,9.1,.3); m=np.zeros((len(vs),len(us)),bool)
        for a_,v in enumerate(vs):
            for b_,u in enumerate(us):
                x,z=u/SC,zp(v); q=ER*ER-(x-c[0])**2-(z-c[2])**2
                if q<=0: continue
                hit=bv.ray_cast(Vector((x,-.3,z)),Vector((0,1,0)),.4)[0]; m[a_,b_]=(hit is None) or hit.y>c[1]-math.sqrt(q)
        cs=np.nonzero(m.sum(0)>0)[0]
        if len(cs)<4: out.append(None); continue
        g=lambda b_:vs[np.nonzero(m[:,b_])[0]]; sd=c[0]>0; l,r=cs[0],cs[-1]; O_,I_=(r,l) if sd else (l,r); pt=[(us[O_],g(O_).mean()),(us[I_],g(I_).mean())]
        for k in (0,1):
            for t in (.22,.5,.78): b_=int(round(O_+(I_-O_)*t)); q=g(b_) if m[:,b_].any() else np.array([171.]); pt.append((us[b_],q.min() if k==0 else q.max()))
        out.append(np.array(pt))
    return out
WN=lambda H,P:ss(-.022,-.050,H[:,1])*ss(66,54,abs(P[:,0]))
side=[(s*x,v) for s in (-1,1) for x,v in ((56,130),(57,150),(57,170),(56,190),(54,208))]
# 1) về mặt thản nhiên
S0=np.array([(0,207),(-13,203),(13,203),(-20,229),(20,229),(0,221),(0,238),(0,264),(0,230),(0,246),(0,254),(-30,250),(30,250),(-42,233),(42,233)],float); F0=feats(0)[6:]
T0_=np.concatenate([F0,[(0,222.6),(0,237),(0,245),(-21.5,243.5),(21.5,243.5),(-36.5,228),(36.5,228)]]); T0_[:,0]*=1
lo_=openlid(h); print('MIDl trước',[l[[0,1,3,6]].round(1).tolist() for l in lo_])
h=warp(h,np.concatenate([S0]+lo_),np.concatenate([T0_]+list(lids(0))),side+[(0,150),(-25,140),(25,140),(0,182),(0,300),(-40,290),(40,290)],lambda H,P:ss(-.022,-.050,H[:,1])*ss(68,56,abs(P[:,0]))*ss(290,262,P[:,1]))
def fitlid(N,tg,n,gain=1.,nr=1.75): # nắn riêng mí cho tới khi đúng đích, không kéo theo mày má
    for _ in range(n):
        lo=openlid(N); S_=[];T_=[]
        for a_,b_ in zip(lo,tg):
            if a_ is None: continue
            S_.append(a_); T_.append(a_+(b_-a_)*gain)
        if not S_: break
        rr=lambda H,P:np.max([ss(ER*nr,ER*1.12,np.linalg.norm(H-c,axis=1)) for c in EYa],0)*ss(-.022,-.04,H[:,1]); an_=[(s*x,v) for s in (-1,1) for x,v in ((25,148),(8,160),(42,155),(25,194),(9,188),(42,190))]; N=warp(N,np.concatenate(S_),np.concatenate(T_),an_,rr)
    return N
h=fitlid(h,lids(0),6); lo_=openlid(h); print('MIDl sau',[l[[0,1,3,6]].round(1).tolist() for l in lo_],'đích',[l[[0,1,3,6]].round(1).tolist() for l in lids(0)])
exec(open('fem.py',encoding='utf8').read())
h=warp(h,np.concatenate([np.array([(0,v) for v in (207,)],float)]),np.array([(0,207.)]),side,lambda H,P:0*P[:,0]) if 0 else h
r_=np.min([np.linalg.norm(h-c,axis=1) for c in EYa],0); h=lap(h,.75*ss(ER*1.0,ER*1.04,r_)*ss(ER*1.75,ER*1.40,r_)*ss(-.022,-.034,h[:,1]),26)
for c in EYa: q_=h-c; l_=np.linalg.norm(q_,axis=1); m_=(r_<ER*2)&(l_<ER*1.055)&(l_>ER*.2)&(r_>ER*1.03); h[m_]=c+q_[m_]/l_[m_][:,None]*ER*1.055
np.save('lid0.npy',np.array(lo_)); exec(open('exp.py',encoding='utf8').read(),dict(globals()))
