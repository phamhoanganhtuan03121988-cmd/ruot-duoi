# Gói Tí mới: giữ áo quần, đồ đạc, chân từ gói cũ; thay đầu, tóc, mắt, răng, tay, quai nón
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; import json,struct; fresh(); SC=SC_=bpy.context.scene; D=bpy.data.objects
L=dict(np.load('hn/lo.npz')); L['teeth_m'][0][:,2]+=.0042
_l=L['head_lv'].reshape(-1,3); _c=L['head_p'][_l].mean(1); _k=~((_c[:,2]<1.432)&((_c[:,1]>.015)|(abs(_c[:,0])>.075))); print('MID lon da thua',(~_k).sum()); L['head_lv']=_l[_k].ravel(); L['head_uv']=L['head_uv'].reshape(-1,3,2)[_k].reshape(-1,2); R=np.load('../hw/raw.npz'); E0=(R['eyeR_p'].mean(0)+R['eyeL_p'].mean(0))/2; exec(open('warp.py',encoding='utf8').read())
src=open('hd.py',encoding='utf8').read(); exec(src[src.index("C={'happy'"):src.index('OUT={}')]); MN=list(C)
old=open('goc.bin','rb').read(); hn=struct.unpack('<I',old[:4])[0]; H=json.loads(old[4:4+hn]); OB=old[4+hn:]; BN=H['bones']; bi={n:i for i,n in enumerate(BN)}
parts=[]; blob=b''; g=lambda a:np.stack([-a[...,0],a[...,2],a[...,1]],-1)
def nrm(P,F): f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); n=np.zeros_like(P); [np.add.at(n,F[:,c],f) for c in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]
def put(n,P,N,U,W,I,C=None,M=None): # P,N,M trong trục Blender
    global blob
    _,fu=np.unique(I,return_index=True); od=I[np.sort(fu)]; mp=np.zeros(len(P),np.int64); mp[od]=np.arange(len(od)); I=mp[I].astype(np.uint32); ix=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,ix,1); w=w/np.maximum(w.sum(1),1e-9)[:,None]; w=np.round(w*255); w[:,0]+=255-w.sum(1); C=np.ones(len(P)) if C is None else C; mo=b''
    if M is not None:
        base=nrm(P,NF[n]) if n in NF else None; q=[]
        for m in M: d=(nrm(P+m,NF[n])-base) if base is not None else m*0; q.append(np.concatenate([g(m[od]),g(d[od])],1).astype(np.float32))
        mo=np.stack(q,1).tobytes()
    b=g(P[od]).astype(np.float32).tobytes()+U[od].astype(np.float32).tobytes()+np.concatenate([np.round(np.clip(g(N[od]),-1,1)*127).astype(np.int8),np.zeros((len(od),1),np.int8)],1).tobytes()+ix[od].astype(np.uint8).tobytes()+w[od].astype(np.uint8).tobytes()+np.repeat(np.clip(C[od]*200,0,255).astype(np.uint8)[:,None],4,1).tobytes()+I.tobytes()+mo
    parts.append({'n':n,'v':len(od),'i':len(I),'o':len(blob),'m':len(M) if M is not None else 0}); blob+=b; print('MID part',n,len(od),len(I)//3)
NF={}
one=lambda n,c:np.eye(len(BN))[[bi[n]]*c]
# ---- phần giữ lại ----
for h in H['parts']:
    if h['n'] not in ('body','shirt','pants','props'): continue
    v,i,o=h['v'],h['i'],h['o']; sz=v*36+i*4; b=OB[o:o+sz]
    if h['n']=='body': # bỏ cẳng tay, bàn tay cũ
        P=np.frombuffer(b,np.float32,v*3).reshape(-1,3); I=np.frombuffer(b,np.uint32,i,v*36).reshape(-1,3); k=~((P[I][:,:,1].mean(1)>.60)); I2=I[k].ravel(); b=b[:v*36]+I2.astype(np.uint32).tobytes(); i=len(I2)
    parts.append({**h,'o':len(blob),'i':i}); blob+=b; print('MID giu',h['n'],i//3)
# ---- lưới nướng ----
def low(n,name,W,C=None):
    p=L[n+'_p']; lv=L[n+'_lv']; uv=L[n+'_uv']; key=np.concatenate([lv[:,None],np.round(uv*16384).astype(np.int64)],1); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); vi=lv[fi]; I=inv.ravel(); nl=L[n+'_n']; M=L[n+'_m']
    global blob; C=None if C is None else C[vi]
    # pháp tuyến biểu cảm tính trên lưới đã gộp
    F=lv.reshape(-1,3); od=np.arange(len(vi)); P=p[vi]; 
    if len(M):
        b0=nrm(p,F); MD=[(nrm(p+m,F)-b0)[vi] for m in M]; put2(name,P,nl[vi],uv[fi],W[vi],I,C,[m[vi] for m in M],MD)
    else: put(name,P,nl[vi],uv[fi],W[vi],I,C)
def put2(n,P,N,U,W,I,C,M,MD):
    global blob
    put(n,P,N,U,W,I,C); h=parts[-1]; _,fu=np.unique(I,return_index=True); od=I[np.sort(fu)]; blob+=np.stack([np.concatenate([g(m[od]),g(d[od])],1).astype(np.float32) for m,d in zip(M,MD)],1).tobytes(); h['m']=len(M)
hp=L['head_p']; EB_=[(lambda q,f:(BVHTree.FromPolygons(q.tolist(),f.tolist()),(q.min(0)+q.max(0))/2))(tr(R[f'eye{k}_p']),R[f'eye{k}_i'].reshape(-1,3)) for k in 'RL']
def day(P,M,mg):
    for t in range(len(M)):
        g_=mg if t==5 else .0004; c=0; w=np.nonzero(np.linalg.norm(M[t],axis=1)>.0006)[0]
        for i in w:
            q=P[i]+M[t][i]
            for T_,o_ in EB_:
                if np.linalg.norm(q-o_)>.022 or q[1]>o_[1]-.002: continue
                a_,n_,_,_2=T_.find_nearest(Vector(q)); n_=(np.array(a_)-o_); n_/=np.linalg.norm(n_); d_=(q-np.array(a_))@n_
                if d_<g_ and d_>-.006: M[t][i]=M[t][i]+n_*(g_-d_); c+=1
        print('MID lon mi',t,c)
day(hp,L['head_m'],.0011)
k2=ss(1.415,1.472,hp[:,2])[:,None]; DR=[Vector(v).normalized() for v in ((0,-1,0),(0,-1,-.35),(.6,-1,-.2),(-.6,-1,-.2),(0,-1,.4),(1,-.6,0),(-1,-.6,0))]; hf0=L['head_lv'].reshape(-1,3); hb0=BVHTree.FromPolygons(hp.tolist(),hf0.tolist()); HC=np.ones(len(hp))
for i in np.nonzero((abs(hp[:,0])<.022)&(hp[:,1]<-.066)&(hp[:,2]>1.537)&(hp[:,2]<1.572))[0]: s_=Vector(hp[i]+L['head_n'][i]*.0004); HC[i]=1-.9*float(ss(.40,.80,np.array(sum(hb0.ray_cast(s_,d_,.05)[0] is not None for d_ in DR)/7)))
print('MID lon mui',(HC<.5).sum()); HCN=HC.copy()
hn_=L['head_n']; zz_=hp[:,2]-ZE; HC=HC*(1-.34*ss(.10,.75,-hn_[:,2])*ss(-.070,-.092,zz_)*ss(.03,.0,hp[:,1])); HC=HC*(1-.10*ss(.055,.068,abs(hp[:,0]))*ss(-.045,-.062,zz_)*ss(-.11,-.09,zz_)*ss(.02,-.01,hp[:,1]))
low('head','head',one('chest',len(hp))*(1-k2)+one('head',len(hp))*k2,HC*1.275)
for K,s in (('L',1),('R',-1)): w=L['hand'+K+'_w']; W=np.zeros((len(w),len(BN))); W[:,bi['f'+K]]=w[:,0]; W[:,bi['h'+K]]=w[:,1]; low('hand'+K,'hand'+K,W)
low('teeth','teeth',one('head',len(L['teeth_p'])))
EY={}
for k in 'RL': p=tr(R[f'eye{k}_p']); EY[k]=(p.min(0)+p.max(0))/2; put('eye',p,R[f'eye{k}_n'],R[f'eye{k}_uv']*[1,-1]+[0,1],one('eye'+k,len(p)),R[f'eye{k}_i'])
p=tr(R['lash_p'],'lash'); F=R['lash_i'].reshape(-1,3); LM0=np.array(list(mor('lash')))
lb=np.arange(len(p)); _,key_=np.unique(np.round(p*1e6).astype(np.int64),axis=0,return_inverse=True); key_=key_.ravel(); lb=key_.copy()
for _ in range(60):
    m_=np.full(len(lb),10**9); fm=lb[F].min(1); [np.minimum.at(m_,F[:,c],fm) for c in range(3)]; m2=np.full(len(lb),10**9); np.minimum.at(m2,key_,np.minimum(m_,lb)); n_=m2[key_]
    if (n_==lb).all(): break
    lb=n_
de=np.array([min(np.linalg.norm(q-EY[k]) for k in 'RL') for q in p]); rt=np.zeros(len(p),int)
for u_ in np.unique(lb): ix=np.nonzero(lb==u_)[0]; rt[ix]=ix[np.argmin(de[ix])]
print('MID soi mi',len(np.unique(lb))); LS=.52; LR=p[np.unique(rt)]; p=p[rt]+LS*(p-p[rt]); LM0=LM0[:,rt]+LS*(LM0-LM0[:,rt]); LM=LM0; day(p,LM,.0014); put2('lash',p,R['lash_n'],R['lash_uv'],one('head',len(p)),F.ravel(),None,list(LM),[x*0 for x in LM])
# ---- đầu làm vật cản ----
hf=L['head_lv'].reshape(-1,3); me=bpy.data.meshes.new('head'); me.from_pydata(hp.tolist(),[],hf.tolist()); o=bpy.data.objects.new('head',me); SC.collection.objects.link(o); a=me.attributes.new('e_5','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',L['head_m'][4].astype(np.float32).ravel()); hb=BVHTree.FromPolygons(hp.tolist(),hf.tolist())
# ---- tóc: mỗi lọn là chùm dải mảnh ----
rg=np.random.default_rng(5); c0=np.array([0,-.002,1.600]); VP=[];VN=[];VU=[];VC=[];VI=[]; nv=0
def cr(P,n):
    P=np.array(P); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,d[-1],n); Q=np.stack([np.interp(u,d,P[:,c]) for c in range(3)],1)
    for _ in range(2): Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    return Q
T0=np.array([0,-.0640,1.5853]); T0[1]=float(json.load(open('ey.json'))[1]); LK=json.load(open('../hw/loi.json')); ev=hp[(abs(hp[:,0])>.068)&(hp[:,2]<1.62)&(hp[:,2]>1.52)&(hp[:,1]>-.03)&(hp[:,1]<.05)]; EB=(np.array([-.0878,.0033,1.533]),np.array([.0878,.0465,1.5975])); print('MID tai',EB)
nj=json.load(open('non.json')); hc=np.array(nj['hc']); cs,sn=math.cos(nj['tilt']),math.sin(nj['tilt'])
def hat(V):
    q=V-hc; y=q[:,1]*cs+q[:,2]*sn; z=-q[:,1]*sn+q[:,2]*cs; lim=np.maximum(.004,(1-(z+.026)/nj['Hn'])*nj['Rn']*.95); r=np.hypot(q[:,0],y); k=np.where(z>-.026,np.minimum(1,lim/np.maximum(r,1e-9)),1); x2=q[:,0]*k; y2=y*k; return np.stack([x2,y2*cs-z*sn,y2*sn+z*cs],1)+hc
exec(open('toc.py',encoding='utf8').read())
VP=np.concatenate(VP); put('hair',VP,np.concatenate(VN),np.concatenate(VU),one('head',len(VP)),np.concatenate(VI),np.concatenate(VC))
# ---- quai nón ----
fs=open('final.py',encoding='utf8').read(); exec(fs[fs.index("def chinstrap()"):fs.index("SC_=bpy.context.scene; TE")].replace("<.040","<.024").replace("[-.066,-.058]","[-.050,-.040]").replace("[-.046,1.509]","[-.030,1.500]").replace(".z-.0022 for",".z-.0030 for").replace("    for _ in range(12): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4\n","""    for _ in range(110):
        P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
        for i in range(1,len(P)-1):
            lo,nn,_t,dd=hbv.find_nearest(Vector(P[i])); s=(Vector(P[i])-lo).dot(nn)
            if dd<.03 and s<.0021: P[i]+=np.array(nn)*(.0021-s)
    P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
""")); ST=chinstrap(); q=co(ST); print('MID lon day',q[abs(q[:,0])<.004].mean(0).round(4),q[abs(abs(q[:,0])-.05)<.004].mean(0).round(4),'cam',hp[(abs(hp[:,0])<.006)&(hp[:,1]<-.05)&(hp[:,2]<1.50)][:,1:].min(0)); ST.data.calc_loop_triangles(); T=np.array([t.vertices for t in ST.data.loop_triangles]); jm=(abs(hp[:,0])<.018)&(hp[:,1]<-.055)&(hp[:,2]<hp[(abs(hp[:,0])<.01)&(hp[:,1]<-.075)][:,2].min()+.012)&(hp[:,1]<-.06); CH=[np.array([0,0,min(0,m[jm][:,2].min())]) for m in L['head_m']]; print('MID cam',jm.sum(),[round(float(c[2])*1000,1) for c in CH])
SQ=q.copy(); M=[c[None]*ss(1.545,1.49,q[:,2])[:,None] for c in CH]; put2('strap',q,nrm(q,T),np.zeros((len(q),2)),one('head',len(q)),T.ravel(),None,M,[m*0 for m in M])
# ---- mồ hôi ----
exec(fs[fs.index("def sweat()"):fs.index("LC=FP[")].replace("g([","gl([")); gl=lambda p:[-p[0],p[2],p[1]]; q_=hp; sw=sweat()
# ---- da đầu dưới tóc: tô sẫm ----
pos=np.load('hn/headpos.npy'); im=bpy.data.images.load(os.path.abspath('hn/head_c.jpg')); n=im.size[0]; a=np.empty(n*n*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(n,n,4)[...,:3]; 
lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); enc=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
TG=np.array([.60,.285,.142]); zz=pos[...,2]; mz=(zz>1.60)&(zz<1.63)&(pos[...,1]<-.06); md=np.median(lin(a[::2,::2][mz]),0); print('MID da',md); FC=TG/md; a=enc(lin(a)*FC)
for K in 'LR':
    i_=bpy.data.images.load(os.path.abspath(f'hn/hand{K}_c.jpg')); q=np.empty(512*512*4,np.float32); i_.pixels.foreach_get(q); q=q.reshape(512,512,4); q[...,:3]=enc(lin(q[...,:3])*FC); o3=bpy.data.images.new('h'+K,512,512); o3.colorspace_settings.name='Non-Color'; o3.pixels.foreach_set(q.ravel()); o3.filepath_raw=os.path.abspath(f'out/hand{K}_c.jpg'); o3.file_format='JPEG'; o3.save(quality=90)
X,Y,Z=pos[...,0],pos[...,1],pos[...,2]; an=abs(np.arctan2(X,-(Y+.0))); hh=np.interp(an,[0,.45,.8,1.0,1.18,1.32,1.5,1.75,2.2,3.15],[1.664,1.663,1.650,1.632,1.600,1.585,1.603,1.600,1.552,1.532]); k=ss(-.004,.012,Z-hh); k=k*~((abs(X)>np.where(Z>1.572,.0775,.070))&(Z<1.5925)&(Y>-.004)&(Y<.047)); k=k.repeat(2,0).repeat(2,1)[...,None]*.94; a=a*(1-k)+np.array([.085,.065,.058])*k
kv=KDTree(len(hp)); [kv.insert(Vector(q),i) for i,q in enumerate(hp)]; kv.balance(); BD=np.linalg.norm(L['head_m'][5],axis=1); wl=np.zeros(X.shape,np.float32); wn=wl.copy(); BD[hp[:,2]<EY['R'][2]-.001]*=0
for y_,x_ in np.argwhere((abs(abs(X)-abs(EY['R'][0]))<.028)&(abs(Z-EY['R'][2])<.020)&(Y<-.03)): r=kv.find_n(Vector((X[y_,x_],Y[y_,x_],Z[y_,x_])),4); d=np.array([1/(t[2]+1e-4) for t in r]); wl[y_,x_]=d@BD[[t[1] for t in r]]/d.sum()
for y_,x_ in np.argwhere((abs(X)<.024)&(Y<-.064)&(Z>1.535)&(Z<1.574)): r=kv.find_n(Vector((X[y_,x_],Y[y_,x_],Z[y_,x_])),4); d=np.array([1/(t[2]+1e-4) for t in r]); wn[y_,x_]=1-d@HCN[[t[1] for t in r]]/d.sum()
print('MID lon phu',(wl>.002).sum(),(wn>.2).sum()); wl=ss(.0010,.0028,wl); wn=ss(.05,.35,wn)
for w_,q_ in ((wl,np.array([.80,.74,.72])),(wn,np.array([.93,.74,.68]))):
    for _ in range(3): w_=np.maximum(w_,(np.roll(w_,1,0)+np.roll(w_,-1,0)+np.roll(w_,1,1)+np.roll(w_,-1,1))/4)
    w_=w_.repeat(2,0).repeat(2,1)[...,None]; a=a*(1-w_)+enc(TG*q_)*w_
# ---- mày, viền mi, môi: vẽ theo ảnh gốc ----
P2=np.load('hn/headpos2.npy'); X2,Y2,Z2=P2[...,0],P2[...,1],P2[...,2]-ZE; U=np.abs(X2)/.000258; V=Z2/.000258; ft=Y2<-.030; sk=enc(TG)
rn=np.random.default_rng(3); lum=a@np.array([.3,.6,.1]); ls_=float(sk@np.array([.3,.6,.1]))
zo=ft&(U<285)&(V>26)&(V<128); kz=(zo*ss(.93*ls_,.80*ls_,lum)).astype(np.float32)
for _ in range(10): kz=np.maximum(kz*.999,(np.roll(kz,1,0)+np.roll(kz,-1,0)+np.roll(kz,1,1)+np.roll(kz,-1,1))/4)
kz=np.clip(kz*1.6,0,1)*zo*ss(26,34,V); a=a*(1-kz[...,None])+sk*kz[...,None]
top=np.interp(U,[46,75,100,150,190,212,235,258],[77,88,93,104,111,106,88,62]); bot=np.interp(U,[46,75,100,150,190,225,258],[37,44,50,62,71,72,60])
sd=np.where(X2>0,1.,2.); hs=lambda q:np.modf(np.abs(np.sin(q)*43758.5453))[0]
sl=np.interp(U,[46,80,130,258],[.35,.9,1.8,3.2]); c_=(U-V*sl/1.0*.55+400)/2.6; i_=np.floor(c_); fr_=c_-i_; n1=hs(i_*12.9898+sd*7)*(1-fr_)+hs((i_+1)*12.9898+sd*7)*fr_
e_=6+0*U; mk_=ss(0,7,V-bot+(n1-.5)*6)*ss(0,6,top-V+(n1-.5)*7)*ss(42,62,U+(n1-.5)*7)*ss(260,248,U)*ft; br_=np.array([.13,.095,.08])*(.75+.6*n1)[...,None]; mk_=(mk_*(.90+.1*n1))[...,None]; a=a*(1-mk_)+br_*mk_
kl=KDTree(len(LR)); [kl.insert(Vector(q),i) for i,q in enumerate(LR)]; kl.balance(); li=np.zeros(U.shape,np.float32)
for y_,x_ in np.argwhere(ft&(np.abs(U-140)<95)&(np.abs(V)<50)): q=P2[y_,x_]; r_=kl.find(Vector(q)); up=LR[r_[1]][2]>ZE-.0005; li[y_,x_]=(.95 if up else .45)*float(ss(.0019 if up else .0011,.0007 if up else .0003,r_[2]))
li=li[...,None]; a=a*(1-li)+np.array([.10,.07,.06])*li; print('MID vien mi',(li>.5).sum(),'may',(mk_>.5).sum())
nc=np.array([[np.abs(hp[HCN<.5][:,0]).mean()+.0012,hp[HCN<.5][:,2].min()-ZE]]); print('MID lon lo mui',nc,hp[HCN<.5].min(0),hp[HCN<.5].max(0))
q1=np.hypot((np.abs(X2)-nc[0,0])/.0060,(Z2-nc[0,1]-.0012)/.0026); nk=(ss(1.15,.45,q1)*(Y2<-.066)*.80)[...,None]; a=a*(1-nk)+np.array([.24,.12,.09])*nk
lp=(ft&(np.abs(X2)<.036))*ss(-.094,-.088,Z2)*ss(-.052,-.060,Z2); rd_=ss(.02,.12,(a[...,0]-a[...,1])-(sk[0]-sk[1])); lk=(lp*rd_*.42)[...,None]; a=a*(1-lk)+(sk*np.array([.96,.86,.86])*(a@np.array([.3,.6,.1])/ls_).clip(.3,1.05)[...,None])*lk
sb=BVHTree.FromPolygons(SQ.tolist(),T.tolist()); sh=np.zeros((n//2,n//2),np.float32); P1=P2[::2,::2]
for y_,x_ in np.argwhere((P1[...,2]>1.44)&(P1[...,2]<1.60)&(P1[...,1]<.02)&(np.abs(P1[...,0])<.10)):
    q=P1[y_,x_]; d1=sb.find_nearest(Vector((q[0],q[1]-.002,q[2]+.0035)))[3]; d0=sb.find_nearest(Vector(q))[3]; sh[y_,x_]=max(.50*float(ss(.0115,.0008,d1)),.62*float(ss(.0032,.0003,d0)))
for _ in range(2): sh=(sh*2+np.roll(sh,1,0)+np.roll(sh,-1,0)+np.roll(sh,1,1)+np.roll(sh,-1,1))/6
print('MID lon bong day',(sh>.2).sum()); sh=sh.repeat(2,0).repeat(2,1)[...,None]; a=a*(1-sh*np.array([.62,.80,.86]))
kh=KDTree(len(VP)); [kh.insert(Vector(v_),i) for i,v_ in enumerate(VP)]; kh.balance(); hs_=np.zeros((n//2,n//2),np.float32)
for y_,x_ in np.argwhere((P1[...,1]<.0)&(P1[...,2]>1.545)&(P1[...,2]<1.675)): q=P1[y_,x_]; hs_[y_,x_]=.46*float(ss(ZE+.012,ZE+.030,q[2])*ss(-.004,-.030,q[1]))*float(ss(.0170,.0040,kh.find(Vector((q[0],q[1]-.004,q[2]+.007)))[2]))
for _ in range(6): hs_=(hs_*2+np.roll(hs_,1,0)+np.roll(hs_,-1,0)+np.roll(hs_,1,1)+np.roll(hs_,-1,1))/6
hs_=hs_.repeat(2,0).repeat(2,1)[...,None]; a=a*(1-hs_*np.array([.60,.78,.84]))
b=np.ones((n,n,4),np.float32); b[...,:3]=a; I2=bpy.data.images.new('hc',n,n); I2.colorspace_settings.name='Non-Color'; I2.pixels.foreach_set(b.ravel()); I2.filepath_raw=os.path.abspath('out/head_c.jpg'); I2.file_format='JPEG'; I2.save(quality=90)
J=H['joints']; J['eyeR']=gl(list(map(float,EY['R']))); J['eyeL']=gl(list(map(float,EY['L'])))
hd=json.dumps({'lid':H['lid'],'parts':parts,'bones':BN,'joints':J,'sweat':sw,'morphs':['happy','surprise','angry','worry','tired','blink']}).encode(); hd+=b' '*(-len(hd)%4); open('out/ti.bin','wb').write(struct.pack('<I',len(hd))+hd+blob); print('MID xong',len(blob)//1000,'KB')
