# 2) môi trên / môi dưới tách theo đường đi trên mặt lưới
import heapq
hc_=h.copy(); ed=[[] for _ in h]
for e_ in HB.data.edges: a_,b_=e_.vertices; L_=float(np.linalg.norm(hc_[a_]-hc_[b_])); ed[a_].append((b_,L_)); ed[b_].append((a_,L_))
def geo(seeds):
    D=np.full(len(hc_),9.); Q=[(0.,int(i)) for i in seeds]
    for _,i in Q: D[i]=0
    heapq.heapify(Q)
    while Q:
        d,i=heapq.heappop(Q)
        if d>D[i]: continue
        for j,l in ed[i]:
            if d+l<D[j]: D[j]=d+l; heapq.heappush(Q,(d+l,j))
    return D
P2=np.stack([h[:,0]*SC,VV(h)],1); fr=h[:,1]<-.085; pick=lambda v:int(np.argmin(((P2-[0,v])**2).sum(1)+1e4*(~fr)+np.maximum(0,h[:,1]+.092)*1e4))
f0=feats(0); sv=(f0[9,1]+f0[10,1])/2; up_,lo2=pick(f0[11,1]),pick(f0[12,1]+1); us_=np.arange(-14,14.1,2.); pk=lambda u,v:int(np.argmin(((P2-[u,v])**2).sum(1)+1e4*(~fr))); up_,lo2=pk(0,f0[11,1]),pk(0,f0[12,1]+1); gU,gL=geo([pk(u,f0[11,1]) for u in us_]),geo([pk(u,f0[12,1]+1) for u in us_]); cu=abs(f0[10,0]); bd=np.maximum(0,abs(P2[:,0])-cu+1.5); ou=ss(0,3.5,bd)*(h[:,1]<-.05); sU=ss(-.0012,.0012,gL-gU)*(1-ou)+ou*ss(1.5+bd*1.1,-1.5-bd*1.1,P2[:,1]-sv); print('MIDm',sv,P2[up_],P2[lo2])
bvn=BVHTree.FromPolygons(h.tolist(),PL_); vis=np.zeros(len(h),bool); box=(abs(P2[:,0])<30)&(P2[:,1]>196)&(P2[:,1]<250)&(h[:,1]<.0)
vis[~box]=True
for i in np.nonzero(box)[0]:
    for dx in (-.5,0,.5):
        d=Vector((dx,-1,0)).normalized(); ht=bvn.ray_cast(Vector(h[i])+d*.0006,d,.3)[0]
        if ht is None: vis[i]=True

for i in np.nonzero((abs(P2[:,0])<28)&(h[:,1]>-.082)&(h[:,1]<.05)&(P2[:,1]>198)&(P2[:,1]<248)&vis)[0]:
    d=Vector((0,-1,0)); ht=bvn.ray_cast(Vector(h[i])+d*.003,d,.3)[0]
    if ht is not None: vis[i]=False
sac=geo(np.nonzero(vis)[0]); at_=HB.data.attributes.new('sac','FLOAT_COLOR','POINT'); at_.data.foreach_set('color',np.repeat(np.clip(sac/.010,0,1)[:,None],4,1).astype(np.float32).ravel()); print('MIDsac',(sac>0).sum())
def seam(u): m=(abs(P2[:,0]-u)<2.2)&fr&(abs(P2[:,1]-sv)<9); a=P2[m&(sU>.5),1].max(); b=P2[m&(sU<=.5),1].min(); return a,b
TS=np.array([.12,.27,.42,.5,.58,.73,.88]); w0=f0[10,0]-f0[9,0]; U0=f0[9,0]+w0*TS; SM=np.array([seam(u) for u in U0]); SMm=SM.mean(1); print('MIDseam',SM.round(1).tolist())
FC=side+[(0,120),(-28,124),(28,124),(0,176),(0,190),(0,300),(-34,285),(34,285)]; EXP={}
L0=np.concatenate(lids(0)); BR=[(k,d_) for k in range(6) for d_ in (-6,6)]; br=lambda F:np.array([F[k]+[0,d_] for k,d_ in BR]); WE=lambda H,P:ss(-.0,-.040,H[:,1])*ss(64,50,abs(P[:,0]))*ss(116,132,P[:,1])*ss(284,262,P[:,1])
ex=np.array([(-27.5,243),(27.5,243),(-40.5,228),(40.5,228)],float); JS=np.array([[1,1],[1,1],[1,.6],[1,.6]])
def raiselid(H,tgt):
    N=H.copy(); U=H[:,0]*SC; Vv=VV(H)
    for l,c,tt in zip(openlid(H),EYa,tgt):
        sg=np.sign(c[0]); cur=lambda q:(lambda T:(T[:,0],T[:,1]))(np.array(sorted([tuple(q[0]),tuple(q[1])]+[tuple(z) for z in q[2:5]]))); us=U*sg; yt=np.interp(us,*cur(l*[sg,1])); yg=np.interp(us,*cur(tt*[sg,1])); yb=yt+(l[5:8,1].mean()-l[2:5,1].mean()); o0,i0=(l*[sg,1])[0,0],(l*[sg,1])[1,0]
        bell=ss(i0-3,i0+4,us)*ss(o0+4,o0-3,us); g_=np.clip(yg-yt,-7,0)*bell; r=np.linalg.norm(H-c,axis=1); w=ss(-15.,-1.,Vv-yt)*ss(.75,.35,(Vv-yt)/np.maximum(yb-yt,1))*(H[:,1]<c[1]); z=H[:,2]-g_*w/SC; dx=H[:,0]-c[0]; near=ss(ER*1.6,ER*1.15,r); rr=np.maximum(r,ER*1.014); y=c[1]-np.sqrt(np.maximum(rr*rr-dx**2-(z-c[2])**2,1e-8)); m=(w*abs(g_))>1e-4; N[m,2]=z[m]; N[m,1]+=((y-H[:,1])*near)[m]
        q=N-c; L=np.linalg.norm(q,axis=1); m=(r>ER*.98)&(L<ER*1.012)&(r<ER*2); N[m]=c+q[m]/L[m][:,None]*ER*1.012
    return N
for e in range(1,6):
    F=feats(e).copy(); F[12]=f0[12]+(F[12]-f0[12]); a,b,vu,vl=inner(e); cv=(a[1]+b[1])/2; q=(4*TS*(1-TS))**.62; ql=(4*TS*(1-TS))**(.95 if e==1 else .62); UT=a[0]+(b[0]-a[0])*TS; op=vu is not None
    tu=np.stack([UT,cv+(vu-cv)*q if op else cv+(SMm-sv)],1); tl=np.stack([UT,cv+(vl-cv)*ql if op else cv+(SMm-sv)],1); jaw=(F[13]-f0[13])[1]; jaw=max(jaw,(tl[3,1]-SMm[3])*.45 if op else jaw); F[13]=f0[13]+[0,jaw]
    bs=[L0,br(f0),ex]; bt=[L0+(np.concatenate(lids(e))-L0)*.35,br(F),ex+np.array([0,jaw*.8])*JS]; sm_=np.stack([U0,SMm],1); iu=[0,1,2,3,4,5,6,7,8,9,10,11]; il=[0,1,2,3,4,5,6,7,8,9,10,12,13]
    A=warp(h,np.concatenate([f0[iu],sm_]+bs),np.concatenate([F[iu],tu]+bt),FC,WE); B=warp(h,np.concatenate([f0[il],sm_]+bs),np.concatenate([F[il],tl]+bt),FC,WE)
    far=ss(.030,.060,np.minimum(gU,gL))[:,None]; w=sU[:,None]*(1-far)+far*ss(sv+3,sv-3,P2[:,1])[:,None]; N=A*w+B*(1-w)
    sk=np.array([((lambda t: t.y if t is not None else y0)(bvn.ray_cast(Vector((x,-.3,z)),Vector((0,1,0)),.4)[0])) if (v<190 and y0<-.03) else y0 for (x,_,z),y0,v in zip(N,h[:,1],P2[:,1])]); er_=np.min([np.linalg.norm(N-c,axis=1) for c in EYa],0); kk=.85*ss(ER*1.25,ER*1.75,er_)*ss(188,176,P2[:,1])*(h[:,1]<-.03); N[:,1]+=(sk-N[:,1])*kk
    dn=np.maximum(0,(h[:,2]-N[:,2]))*(1-w[:,0])*ss(-.030,-.068,h[:,1]); N[:,1]+=dn*.30
    if op: k=np.exp(-(((abs(P2[:,0])-abs(b[0]))/9.)**2)-((P2[:,1]-sv)/8.)**2)*(h[:,1]<-.05); N[:,1]+=k*max(0,(abs(b[0])-abs(f0[10,0])))*.00022
    if e==1: k=np.exp(-((abs(P2[:,0])-30)/9.)**2-((P2[:,1]-196)/9.)**2)*(h[:,1]<-.04); N[:,1]-=.0042*k; N[:,2]+=.0016*k
    if e==1: # nếp cười từ cánh mũi vòng xuống quanh khoé miệng, bọng mắt dưới
        au=abs(P2[:,0]); vv_=P2[:,1]; fu=np.interp(vv_,[200,208,216,224,234],[17,23,29,33,33]); k=np.exp(-((au-fu)/2.6)**2)*ss(199,206,vv_)*ss(236,226,vv_)*(h[:,1]<-.04); N[:,1]+=.0022*k; k=np.exp(-((au-25)/11.)**2-((vv_-181.5)/2.6)**2)*(h[:,1]<-.03); N[:,1]-=.0011*k
    r0=np.min([np.linalg.norm(h-c,axis=1) for c in EYa],0)
    for c in EYa: q_=N-c; l_=np.linalg.norm(q_,axis=1); m_=(np.linalg.norm(h-c,axis=1)<ER*2)&(l_<ER*1.06)&(r0>ER*1.03); N[m_]=c+q_[m_]/l_[m_][:,None]*ER*1.06
    EXP[e]=N-h
def blink(h): # mí trên trượt theo mặt nhãn cầu xuống gặp mí dưới
    N=h.copy(); ll=openlid(h)
    for l,c in zip(ll,EYa):
        sg=np.sign(c[0]); q=l*[sg,1]; T=np.array(sorted([tuple(q[0]),tuple(q[1])]+[tuple(z) for z in q[2:5]])); B=np.array(sorted([tuple(q[0]),tuple(q[1])]+[tuple(z) for z in q[5:8]])); us=P2[:,0]*sg; yt=np.interp(us,T[:,0],T[:,1]); yb=np.interp(us,B[:,0],B[:,1]); g_=yb-yt+.9; w=ss(-10.5,-1.2,P2[:,1]-yt)*(P2[:,1]<(yt+yb)/2)*ss(q[1,0]-2.5,q[1,0]+1,us)*ss(q[0,0]+2.5,q[0,0]-1,us)
        r=np.linalg.norm(h-c,axis=1); w=w*ss(ER*1.75,ER*1.35,r)*(h[:,1]<c[1]); z=h[:,2]-g_*w/SC; dx=h[:,0]-c[0]; rr=np.maximum(r,ER*1.014)+.0004*w; y=c[1]-np.sqrt(np.maximum(rr*rr-dx**2-(z-c[2])**2,1e-8)); m=w>0; N[m,2]=z[m]; N[m,1]+=(y-h[:,1])[m]*np.minimum(1,w*3)[m]
    return N
EXP['b']=np.zeros_like(h); print('MIDb',[None if l is None else l.round(1).tolist() for l in openlid(h+EXP['b'])])
for k,v in EXP.items(): at_=HB.data.attributes.new(f'e_{k}','FLOAT_VECTOR','POINT'); at_.data.foreach_set('vector',v.astype(np.float32).ravel()); print('MIDe',k,(np.linalg.norm(v,axis=1).max()*1000).round(1),'mm')
