# Hùng Hổ: thân trần, áo lót, giáp vảy, giáp vai, đai, tà giáp, quần, ủng, kiếm, mũ trụ
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from rig import *; import random
from mathutils import Euler
fresh(); R=random.Random(5); D=bpy.data.objects
LEA,ROPE,MAT,GOURD,METAL=range(5); PUR,SKF,SLV,GOLD,SASH,BRN,WRP,SOLE,PAPER,FLAP,TAS=range(10,21); PLT,EMB,BRD,DSC=22,23,24,25; P=[]; G={}
exec(open('hp.py',encoding='utf8').read())
RED='#7c2a24'; REDS='#8e2a26'; BZ='#775b39'; GO='#9c7a44'; DK='#4a3526'; LB='#4b372b'
def grp(n): G.setdefault(n,[]).extend(P); P.clear()
def setw(o,W):
    o.vertex_groups.clear()
    for j in np.nonzero(W.sum(0)>1e-6)[0]:
        g=o.vertex_groups.new(name=BN[j])
        for i in np.nonzero(W[:,j]>1e-4)[0]: g.add([int(i)],float(W[i,j]),'REPLACE')
    return o
def one(o,**kw): W=np.zeros((len(o.data.vertices),len(BN))); [W.__setitem__((slice(None),bi[k]),v) for k,v in kw.items()]; return setw(o,W)
def BV(o): bpy.context.view_layer.update(); return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def lerp(z,Z,X): i=np.argsort(Z); return np.interp(z,np.array(Z)[i],np.array(X)[i])
def fixn(ob): bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return ob
def ring(p,r,kind=GOLD,col=GO,bone=None,k=7,n=96,it=3):
    p=np.asarray(p,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.concatenate([p,p[:1]]),axis=0),axis=1))]); pp=np.concatenate([p,p[:1]]); s=np.linspace(0,L[-1],n,endpoint=False); q=np.stack([np.interp(s,L,pp[:,i]) for i in range(3)],1)
    for _ in range(it): q=(np.roll(q,1,0)+2*q+np.roll(q,-1,0))/4
    return tube(np.concatenate([q,q[:1]]),r,k,kind,col,bone,cap=False)
def lat(c,pr,kind,col,bone,k=28,ax=(0,0,1.),flat=1.,side=None):
    ax=np.array(ax,float); ax/=np.linalg.norm(ax); e1=np.array(side,float) if side is not None else np.cross(ax,[0,1,0] if abs(ax[1])<.9 else [1,0,0]); e1-=ax*(e1@ax); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); L=np.concatenate([[0],np.cumsum([math.hypot(pr[i+1][0]-pr[i][0],pr[i+1][1]-pr[i][1]) for i in range(len(pr)-1)])]); V=[];uv=[]
    for (r_,z),l_ in zip(pr,L):
        for j in range(k+1): b=j/k*6.28318; V.append(np.array(c)+ax*z+(e1*math.cos(b)+e2*math.sin(b)*flat)*r_); uv.append((j/k,l_))
    return fixn(add(V,grid(len(pr),k+1),kind,col,bone,uv))
def slab(m,nr,th,kind,col,uv): # tấm cong có độ dày: m (a,b,3), nr pháp tuyến ngoài
    a,b=m.shape[:2]; V=np.concatenate([(m+nr*th).reshape(-1,3),m.reshape(-1,3)]); F=grid(a,b); N0=a*b; rim=[j for j in range(b)]+[i*b+b-1 for i in range(1,a)]+[(a-1)*b+j for j in range(b-2,-1,-1)]+[i*b for i in range(a-2,0,-1)]; F2=F+[tuple(i+N0 for i in f[::-1]) for f in F]+[(rim[i],N0+rim[i],N0+rim[(i+1)%len(rim)],rim[(i+1)%len(rim)]) for i in range(len(rim))]
    o=fixn(add(V,F2,kind,col,None,list(uv)+[(-9,-9)]*N0)); return o,(m+nr*th).reshape(-1,3)[rim]
def nrm_(m): du=np.gradient(m,axis=1); dv=np.gradient(m,axis=0); n=np.cross(du,dv); return n/np.maximum(np.linalg.norm(n,axis=2),1e-9)[...,None]
PLV=[];PLF=[];PLU=[];PLC=[];PLP=[]
def plate(c,ex,ey,n,w,h,th=.0030,tone=1.,wt=None): # một lá giáp, ex ngang, ey xuống, n ra ngoài
    out=[(-1,-1),(1,-1),(1,.42),(.78,.84),(.30,1.0),(-.30,1.0),(-.78,.84),(-1,.42)]; s=len(PLV)
    for x,y in out: PLV.append(c+ex*x*w+ey*y*h+n*(th*(.75-.18*abs(x)))); PLU.append((x*.5+.5,y*.5+.5))
    PLV.append(c+n*th*1.35); PLU.append((.5,.5))
    for x,y in out: PLV.append(c+ex*x*w+ey*y*h-n*th*.35); PLU.append((x*.5+.5,y*.5+.5))
    k=len(out)
    for i in range(k): j=(i+1)%k; PLF.append((s+i,s+j,s+k)); PLF.append((s+j,s+i,s+k+1+i,s+k+1+j))
    PLC.extend([tone]*(2*k+1)); PLP.extend([wt if wt is not None else -1]*(2*k+1))
def flush(col,wf): # gom các lá thành một vật
    global PLV,PLF,PLU,PLC,PLP
    o=add(np.array(PLV),PLF,PLT,col,None,PLU); c=np.array(srgb(col))*np.array(PLC)[:,None]; o.data.color_attributes['col'].data.foreach_set('color',np.concatenate([c,np.ones((len(c),1))],1).astype(np.float32).ravel()); fixn(o); setw(o,wf(np.array(PLV),np.array(PLP))); o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons)) if 0 else None; o.data.set_sharp_from_angle(angle=.75); PLV,PLF,PLU,PLC,PLP=[],[],[],[],[]; return o
# ===== thân trần =====
B=body(['GEO-body_male_stylized'])[0]; B.location=(0,0,0); S,E,H=[np.array(J[k]) for k in ('uL','fL','hL')]; dA=(E-S)/np.linalg.norm(E-S); dF=(H-E)/np.linalg.norm(H-E); mx=lambda c:np.array([abs(c.x),c.y,c.z])
def part(name,keep):
    o=B.copy(); o.data=B.data.copy(); o.name=name; bpy.context.scene.collection.objects.link(o); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if not keep(f.calc_center_median())],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); return o
arm=part('body',lambda c:(abs(c.x)>.20 and (mx(c)-S)@dA>.06 and c.z>.66)); smooth(arm); aq0=co(arm)
exec(open('curl.py',encoding='utf8').read()); curl(arm)
def attr(o,kind,col): n=len(o.data.vertices); k=np.zeros((n,4),np.float32); k[:,0]=kind; k[:,3]=1; c=o.data.color_attributes.new('col','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.concatenate([np.tile(srgb(col),(n,1)),np.ones((n,1))],1).astype(np.float32).ravel()); c=o.data.color_attributes.new('kd','FLOAT_COLOR','POINT'); c.data.foreach_set('color',k.ravel())
def shellof(name,keep,off,it,planes): # vỏ nở từ thân, cắt phẳng, làm mượt
    o=part(name,keep); bm=bmesh.new(); bm.from_mesh(o.data)
    for c,n in planes: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector(c),plane_no=Vector(n),dist=1e-5,clear_outer=True)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(o.data); bd=np.array([v.is_boundary for v in bm.verts]); bm.free(); p=co(o); e=np.empty(len(o.data.edges)*2,np.int64); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); dg=np.bincount(e.ravel(),minlength=len(p))
    for _ in range(it): S1=np.zeros_like(p); np.add.at(S1,e[:,0],p[e[:,1]]); np.add.at(S1,e[:,1],p[e[:,0]]); q=S1/dg[:,None]; p=np.where(bd[:,None],p,p+(q-p)*.5)
    setco(o,p); nr=np.empty(len(p)*3,np.float32); o.data.vertex_normals.foreach_get('vector',nr); setco(o,p+nr.reshape(-1,3)*off); smooth(o); return o
# áo lót đỏ: phần cổ, vai
o=shellof('tn',lambda c:(c.z>1.34 or (abs(c.x)>.15 and c.z>1.27)) and c.z<1.50 and abs(c.x)<.215,.006,10,[((0,0,1.452),(0,.10,1))]); attr(o,PUR,RED); P.append(o); one(o,chest=1.)
# tay áo
for s in (1,-1):
    K='L' if s>0 else 'R'; S1,d1=S*np.array([s,1,1]),dA*np.array([s,1,1]); e1=np.cross(d1,[0,1,0]); e1/=np.linalg.norm(e1); e2=np.cross(d1,e1); V=[];uv=[]; n=60; pr=[(-.030,.060),(.0,.074),(.04,.080),(.08,.081),(.12,.0835),(.155,.087),(.180,.0905),(.1825,.0885),(.16,.080),(.12,.072)]
    for t_,r_ in pr:
        for j in range(n): b=j/n*2*np.pi; g_=ss(.03,.18,t_); w=1+g_*(.045*math.sin(b*3+1+s)+.028*math.sin(b*7+2)); V.append(S1+[0,.008,0]+d1*(t_+.012*g_*math.sin(b+1))+(e1*math.cos(b)+e2*math.sin(b)*1.02)*r_*w); uv.append((j/n,t_))
    o=fixn(add(V,grid(len(pr),n,False,True),PUR,RED,None,uv)); t_=np.array(V)@d1-S1@d1; one(o,**{'u'+K:ss(-.04,.04,t_),'chest':1-ss(-.04,.04,t_)})
# khăn cổ đỏ
def necksc(z0,rx,ry,r,ph,cy=.012): return ring([(rx*math.sin(b),cy-ry*math.cos(b),z0+.016*math.cos(b+math.pi)*1.0+.006*math.sin(b*2+ph)) for b in np.linspace(np.pi,3*np.pi,72,endpoint=False)],r,PUR,'#83302a','chest',12,96)
necksc(1.452,.098,.098,.020,0); necksc(1.476,.086,.088,.017,1.7)
grp('shirt')
# ===== giáp thân =====
CU=shellof('cu',lambda c:c.z>.98 and c.z<1.50 and abs(c.x)<.205,.016,26,[((0,0,1.045),(0,0,-1)),((.160,0,1.3),(1,0,.38)),((-.160,0,1.3),(-1,0,.38)),((0,.0,1.425),(0,.10,1))]); attr(CU,LEA,DK); P.append(CU); TB=BV(CU)
def cw(P_,*_): W=np.zeros((len(P_),len(BN))); k=ss(1.06,1.22,P_[:,2]); W[:,bi['chest']]=k; W[:,bi['spine']]=1-k; return W
setw(CU,cw(co(CU)))
def loops(o):
    bm=bmesh.new(); bm.from_mesh(o.data); nb={}
    for e_ in bm.edges:
        if e_.is_boundary:
            for a_,b_ in (tuple(e_.verts),tuple(e_.verts)[::-1]): nb.setdefault(a_.index,[]).append(b_.index)
    bm.free(); p=co(o); out=[]; seen=set()
    for st_ in nb:
        if st_ in seen: continue
        L=[st_]; seen.add(st_)
        while True:
            nx=[v for v in nb[L[-1]] if v not in seen]
            if not nx: break
            L.append(nx[0]); seen.add(nx[0])
        if len(L)>12: out.append(p[L])
    return out
for l_ in loops(CU): o=ring(l_,.0062,METAL,GO,None,8,110,6); setw(o,cw(co(o))); print('MIDvien',len(l_),l_.mean(0).round(2))
def onc(b,z,off=0): # điểm trên giáp theo góc
    d=np.array([math.sin(b),-math.cos(b),0]); c=np.array([0,-.030,z]); r=TB.ray_cast(Vector(c+d*.45),Vector(-d),.45); return (np.array(r[0])+np.array(r[1])*off,np.array(r[1])) if r[0] else (None,None)
for ir,z in enumerate(np.linspace(1.385,1.068,11)):
    hh=.0225; n=int(round(40+4*ss(1.15,1.35,z))); 
    for j in range(n):
        b=(j+.5*(ir%2))/n*2*np.pi; p,nn=onc(b,z,.0045)
        if p is None or abs(p[0])>np.interp(z,[1.05,1.2,1.3,1.4],[.21,.176,.150,.116]): continue
        q,_=onc(b,z-.02,.0075); q2,_=onc(b+.05,z,.0045)
        if q is None or q2 is None: continue
        ey=q-p; ey/=np.linalg.norm(ey); ex=q2-p; ex-=ey*(ex@ey); ex/=np.linalg.norm(ex)+1e-9; n_=np.cross(ey,ex); n_=n_*np.sign(n_@nn); per=2*math.pi*math.hypot(p[0],p[1]+.03)/n; plate(p+n_*.001,ex,ey,n_,min(.0165,per*.49),hh,.0034,R.uniform(.78,1.18))
flush(BZ,cw)
# hộ tâm kính trước và sau
for b,z,r_ in ((0,1.262,.050),(math.pi,1.262,.054)): p,nn=onc(b,z,.006); lat(p,[(r_,-.004),(r_*1.02,.004),(r_*.93,.0085),(r_*.88,.0060),(r_*.80,.0070),(r_*.5,.0115),(.0005,.0140)],DSC,GO,'chest',44,nn); ring([p+nn*.006+np.cross(nn,[0,0,1.])*math.cos(a)*r_*.97+np.array([0,0,1.])*math.sin(a)*r_*.97 for a in np.linspace(0,6.283,44,endpoint=False)],.0034,METAL,'#b38b4a','chest',7,60)
# nẹp giữa và dây da vai
for s in (1,-1):
    top_=[]; 
    for y_ in np.linspace(-.080,.070,15): r=TB.ray_cast(Vector((s*.092,y_,1.7)),Vector((0,0,-1)),1); r=r if r[0] and r[0].z>1.31 else (None,None); top_.append((np.array(r[0])+np.array(r[1])*.007,np.array(r[1])) if r[0] else None)
    top_=[t for t in top_ if t]; strap([t[0] for t in top_],.0150,.0035,[t[1] for t in top_],'chest','#5a3f2c'); 
    for t in (top_[1],top_[-2]): buckle(t[0]+t[1]*.004,t[1],[0,1,0],.017,'chest')
# ===== giáp vai 2 lớp =====
for s in (1,-1):
    K='L' if s>0 else 'R'; sg=np.array([s,1,1]); S1=(S+[.004,.008,.012])*sg; d1=dA*sg; ou=np.cross([0,1.,0],dA)*-1; ou=ou if ou[2]>0 else -ou; ou=ou*sg; yy=np.array([0,1.,0])
    for lay,(t0,t1,r0,r1,hw_,mixu) in enumerate(((.040,.142,.103,.121,1.50,.88),(-.088,.070,.062,.117,1.62,.55))):
        na,nb_=12,30; m=np.zeros((na+1,nb_+1,3)); uv=[]
        for i in range(na+1):
            q=i/na; t_=t0+(t1-t0)*q; r_=r0+(r1-r0)*(math.sin(q*1.571)**.9 if lay else q)
            for j in range(nb_+1): a=(j/nb_*2-1); b=a*hw_*(.93+.07*q); dr=.012*(1-abs(a)**2.5)*q; pp=S1+d1*(t_+dr*.8-.010*abs(a)**3*q)+(ou*math.cos(b)+yy*math.sin(b)*1.04)*(r_+.004*math.cos(a*3)); m[i,j]=pp; uv.append((a*.5+.5,q*.62 if lay else q*.42))
        nr=nrm_(m); c0=S1+d1*(t0+t1)/2; nr=nr*np.sign(((m-c0)*nr).sum(2).mean()); o,rim=slab(m,nr,.0055,EMB,BZ,uv); kw={'u'+K:mixu,'chest':1-mixu}; one(o,**kw); one(tube(np.concatenate([rim,rim[:1]]),.0050,7,METAL,GO,cap=False),**kw)
        inn=m[2:-2,2:-2]; ed=np.concatenate([inn[:,0],inn[-1,1:],inn[:-1,-1][::-1],inn[0,1:-1][::-1]]); en=nr[2:-2,2:-2]; en=np.concatenate([en[:,0],en[-1,1:],en[:-1,-1][::-1],en[0,1:-1][::-1]]); one(tube(np.concatenate([ed+en*.0062,(ed+en*.0062)[:1]]),.0020,5,METAL,'#94713a',cap=False),**kw)
        for a in (.08,.5,.92): j=int(a*nb_); p_=m[na-1,j]+nr[na-1,j]*.0062; one(lat(p_,[(.0062,-.001),(.0055,.0025),(.003,.0042),(.0005,.0046)],METAL,GO,None,12,nr[na-1,j]),**kw)
# ===== bao tay =====
for s in (1,-1):
    K='L' if s>0 else 'R'; sg=np.array([s,1,1]); E1,d1=E*sg,dF*sg; LF=np.linalg.norm(H-E); e1=np.cross(d1,[0,1,0]); e1/=np.linalg.norm(e1); e2=np.cross(d1,e1); aq=aq0[aq0[:,0]*s>0]; ta=(aq-E1)@d1; tk=np.linspace(LF*.10,LF*1.0,18); ck=[];rk=[]
    for t_ in tk: q=aq[abs(ta-t_)<.010]; c_=(q.min(0)+q.max(0))/2; c_=c_+d1*(t_-(c_-E1)@d1); rr=np.linalg.norm((q-c_)-np.outer((q-c_)@d1,d1),axis=1); ck.append(c_); rk.append(np.percentile(rr,92))
    ck=np.array(ck);rk=np.array(rk); 
    for _ in range(3): ck[1:-1]=(ck[:-2]+2*ck[1:-1]+ck[2:])/4; rk[1:-1]=(rk[:-2]+2*rk[1:-1]+rk[2:])/4
    A=lambda q:np.array([np.interp(q*LF,tk,ck[:,i]) for i in range(3)]); Rr=lambda q:float(np.interp(q*LF,tk,rk)); q0,q1=.24,.95; V=[];uv=[]; n=40; pr=[(q0+.02,-.003),(q0-.012,.006),(q0,.0125),(q0+.03,.0100)]+[(q,.0078) for q in np.linspace(q0+.07,q1-.06,9)]+[(q1-.03,.0098),(q1,.0120),(q1+.012,.006),(q1-.01,-.002)]
    for q,o_ in pr:
        for j in range(n+1): b=j/n*2*np.pi; V.append(A(q)+(e1*math.cos(b)+e2*math.sin(b))*(Rr(q)+o_)); uv.append((j/n*1.6,(q-q0)*.62))
    one(fixn(add(V,grid(len(pr),n+1),EMB,'#6c5038',None,uv)),**{'f'+K:1.})
    for q,o_ in ((q0-.002,.0125),(q0+.055,.0095),(q1-.05,.0095),(q1,.0118)): one(ring([A(q)+(e1*math.cos(b)+e2*math.sin(b))*(Rr(q)+o_) for b in np.linspace(0,6.283,40,endpoint=False)],.0036,METAL,GO,None,7,60),**{'f'+K:1.})
# ===== đai lưng đỏ =====
grp('props'); n=120; m=36; V=[];uv=[]; zt,zb=1.128,1.018; HWs=([1.14,1.10,1.06,1.02],[.147,.146,.149,.157]); YFs=([1.14,1.08,1.02],[-.168,-.166,-.170]); YBs=([1.14,1.08,1.02],[.078,.076,.084])
for i in range(m+1):
    q=i/m; z0=zt+(zb-zt)*q
    for j in range(n):
        b=j/n*2*np.pi; z=z0+.008*math.sin(b+.6)*(1-abs(2*q-1)); hw=lerp(z0,*HWs); yf=lerp(z0,*YFs); yb=lerp(z0,*YBs); f_=q*5+.55*math.sin(b+.4)+.35*math.sin(b*2+1)+.25*math.sin(b*3); w=abs((f_%1)-.5)*2; r_=.0075*(1-w**2.2)+.0060-.008*(abs(2*q-1)**14); V.append(((hw+r_)*math.sin(b),(yf+yb)/2-((yb-yf)/2+r_)*math.cos(b),z)); uv.append((b*.16,f_*.018))
o=fixn(add(V,grid(m+1,n,False,True),SASH,REDS,None,uv)); zv=np.array(V)[:,2]; W=np.zeros((len(V),len(BN))); W[:,bi['spine']]=ss(1.03,1.11,zv); W[:,bi['hips']]=1-W[:,bi['spine']]; setw(o,W); SB=BV(o)
def around(th,z,off): d=np.array([math.sin(th),-math.cos(th),0]); c=np.array([0,-.045,z]); r=SB.ray_cast(Vector(c+d*.5),Vector(-d),.5); return (np.array(r[0]) if r[0] else c+d*.15)+d*off,d
# ===== tà vải + tà giáp =====
Zs=[1.06,1.02,.96,.88,.78,.70,.60,.50]; HW=[.146,.150,.166,.186,.210,.230,.252,.272]; YF=[-.166,-.170,-.186,-.204,-.222,-.234,-.246,-.256]; YB=[.076,.082,.104,.128,.154,.174,.196,.214]
def skp(th,z,o_=0.,fa=1.): hw,yf,yb=lerp(z,Zs,HW),lerp(z,Zs,YF),lerp(z,Zs,YB); yc=(yf+yb)/2; hd=(yb-yf)/2; g=ss(.98,.6,z)*fa; fo=.011*g*np.sin(th*5+1.1)+.008*g*np.sin(th*11+z*4)+.004*g*np.sin(th*19+2); return np.array([(hw+o_+fo)*math.sin(th),yc-(hd+o_+fo)*math.cos(th),z])
def sheet(f0,f1,nu,nv,kind,col,off,s,hem,uvf,fa=1.,zt_=1.045):
    m=np.zeros((nv+1,nu+1,3));T=np.zeros((nv+1,nu+1));uv=[]
    for i in range(nv+1):
        for j in range(nu+1):
            a_=j/nu; z=zt_+(hem(.0)-zt_)*i/nv
            for _ in range(3): th=f0(z)+(f1(z)-f0(z))*a_; z=zt_+(hem(a_)-zt_)*i/nv
            m[i,j]=skp(s*th,z,off,fa); T[i,j]=s*th; uv.append(uvf(a_,i/nv,z-hem(a_)))
    return m,T,uv
def skt(o,m,T): # trọng số theo điểm gần nhất trên tấm
    kd=KDTree(m.shape[0]*m.shape[1]); f=m.reshape(-1,3); [kd.insert(Vector(p),i) for i,p in enumerate(f)]; kd.balance(); q=co(o); th=np.array([T.ravel()[kd.find(Vector(p))[1]] for p in q]); return setw(o,skw(q,th))
for s in (1,-1): # vải đỏ dưới giáp
    for f0,f1 in ((lambda z:.02+.45*ss(.95,.60,z)*.4,lambda z:1.62),(lambda z:1.55,lambda z:math.pi)):
        m,T,uv=sheet(f0,f1,34,30,SKF,'#74281f',0.,s,lambda a_:.575+.02*math.sin(a_*5+s),lambda a_,q,v:(a_,v)); o=add(m.reshape(-1,3),grid(31,35) if s<0 else [f[::-1] for f in grid(31,35)],SKF,'#74281f',None,uv); setw(o,skw(co(o),T.ravel())); e_=np.concatenate([m[4:,0],m[-1,1:]]); o=tube(e_,.0024,5,SKF,'#5e1f1a'); skt(o,m,T)
SKB=[BV(o_) for o_ in P if len(o_.data.vertices)>800]; grp('shirt')
def tasset(s,t0,t1,hz,off,nr_): # một phiến tà giáp
    f0=lambda z:t0+.03*ss(1.0,.7,z)*0; f1=lambda z:t1; hem=lambda a_:hz-.016*(1-(2*a_-1)**2); na,nb_=20,18; m,T,uv=sheet(f0,f1,nb_,na,BRD,DK,off,s,hem,lambda a_,q,v:(min(a_,1-a_)*(t1-t0)*.22,v),.0); nr=nrm_(m); c=np.array([0,-.04,.85]); nr=nr*np.sign(((m-c)*nr).sum(2).mean()); o,rim=slab(m,nr,.0050,BRD,'#54402a',uv); T=T*0+s*(t0+t1)/2; skt(o,m,T); o=tube(np.concatenate([rim,rim[:1]]),.0042,6,METAL,GO,cap=False); skt(o,m,T)
    L=(1.045-hz)-.045; rows=max(3,int(L/.036)); 
    for r_ in range(rows+1):
        q=(r_+.2)/(rows+.2)*(L/(1.045-hz)); i=q*na; w_=(t1-t0)*lerp(1.045+(hz-1.045)*q,Zs,HW); n_=max(3,int(round(w_/.030))); 
        for j in range(n_):
            a_=.055+(.89)*(j+.5)/n_; b=a_*nb_; g=lambda M,i,b:(lambda i0,b0:(M[i0,b0]*(1-(b-b0))+M[i0,b0+1]*(b-b0))*(1-(i-i0))+(M[i0+1,b0]*(1-(b-b0))+M[i0+1,b0+1]*(b-b0))*(i-i0))(min(int(i),na-1),min(int(b),nb_-1)); p=g(m,i,b); nn=g(nr,i,b); nn/=np.linalg.norm(nn); ey=g(m,min(i+.8,na),b)-p; ey/=np.linalg.norm(ey); ex=np.cross(nn,ey); ey2=ey+nn*.10; plate(p+nn*.0085+ey*.004,ex,ey2/np.linalg.norm(ey2),nn,w_*.89/n_*.49,.0225,.0034,R.uniform(.75,1.15),T[min(int(i),na),min(int(b),nb_)])
for s in (1,-1): tasset(s,1.02,2.02,.665,.012,4); tasset(s,.10,.96,.700,.018,4); tasset(s,2.08,3.02,.660,.018,4)
flush('#6c5335',lambda V_,th:skw(V_,th)); TSB=[BV(o_) for o_ in P if len(o_.data.vertices)>600]; grp('props')
# ===== đuôi đai dài bay sau hông =====
kc,_=around(2.35,1.070,.014)
def knot(c,r,rot,seed,col=REDS):
    V=[];uv=[]
    for i in range(17):
        for j in range(28): a_=i/16*np.pi; b=j/28*2*np.pi; d_=np.array([math.sin(a_)*math.cos(b),math.sin(a_)*math.sin(b),math.cos(a_)]); w=1+.10*math.sin(b*3+a_*4+seed)+.07*math.sin(a_*9+b*2); V.append(d_*np.array(r)*w); uv.append((b*.02,a_*.02))
    return fixn(add(np.array(V)@np.array(Euler(rot).to_matrix()).T+c,grid(17,28,False,True),SASH,col,'hips',uv))
knot(kc,(.026,.020,.028),(0,.3,.6),0); knot(kc+[-.012,.014,-.006],(.015,.017,.026),(.3,0,.9),2)
def drape(th0,th1,z1,off,ph,col,nu=22,nv=54):
    V=[];uv=[];Q=[]
    for i in range(nv+1):
        q=i/nv; wd=.22+.78*ss(0,.40,q); tm=(th0+th1)/2+.10*q
        for j in range(nu+1):
            a_=j/nu; th=tm+(a_-.5)*(th1-th0)*wd; z=1.068+(z1-1.068)*q-.030*(a_-.5)*q; p=skp(th,min(z,1.045),0,0); d=np.array([math.sin(th),-math.cos(th),0]); k=ss(0,.12,q); f=.0110*math.sin(a_*11+ph+q*1.5)*(1-.4*q)+.014*q*math.sin(q*5+ph); pp=p+d*(off+f+.030*q); pp[2]=z; V.append(np.array([kc[0],kc[1],0])*(1-k)+pp*np.array([1,1,0])*k+np.array([0,0,z])); uv.append((a_,(1-q)*(1.068-z1)))
    V=np.array(V); m=V.reshape(nv+1,nu+1,3); Q=np.repeat(np.linspace(0,1,nv+1),nu+1)
    def ww(o_,q): W=np.zeros((len(q),len(BN))); k2=ss(.25,.65,q); k0=ss(.0,.10,q); W[:,bi['hips']]=1-k0; W[:,bi['sash']]=k0*(1-k2); W[:,bi['sash2']]=k0*k2; return setw(o_,W)
    F=grid(nv+1,nu+1); N0=len(V); tc=(th0+th1)/2; inn=V-np.array([math.sin(tc),-math.cos(tc),0])*.0024; ob=add(np.concatenate([V,inn]),[f_[::-1] for f_ in F]+[tuple(i+N0 for i in f_) for f_ in F],FLAP,col,None,uv+uv); ww(ob,np.concatenate([Q,Q])); ed=np.concatenate([m[5:,0],m[-1,1:],m[5:-1,-1][::-1]]); o_=tube(ed,.0022,5,SASH,'#7c2320'); ww(o_,np.clip((1.068-co(o_)[:,2])/(1.068-z1),0,1))
drape(1.95,2.75,.500,.046,.4,REDS); drape(1.55,2.20,.590,.050,2.3,'#852623')
# khăn đai buông trước
kf,_=around(-.20,1.066,.010); knot(kf,(.024,.016,.024),(0,.4,0),1); FT=[]
for x0,x1,z1,ph in ((-.085,-.020,.690,.2),(-.040,.040,.760,1.9)):
    V=[];uv=[]; nu,nv=12,34
    for i in range(nv+1):
        q=i/nv; k=ss(0,.14,q)
        for j in range(nu+1): a_=j/nu; x=(x0+(x1-x0)*a_)*k*(1+.25*q)+kf[0]*(1-k); z=1.062+(z1-1.062)*q-.02*a_*q; hs=[b_.ray_cast(Vector((x,-.7,z)),Vector((0,1,0)),1)[0] for b_ in TSB+[SB]]; ys=min([h_.y for h_ in hs if h_ is not None]+[-.17]); V.append((x,(ys-.012-.006*math.sin(a_*9+ph+q*2)-.004*(ph>1))*k+(kf[1]-.004)*(1-k),z)); uv.append((a_,(1-q)*(1.062-z1)))
    V=np.array(V); m=V.reshape(nv+1,nu+1,3); 
    for _ in range(4): m[1:-1,:,1]=np.minimum(m[1:-1,:,1],(m[:-2,:,1]+m[2:,:,1])/2)
    V=m.reshape(-1,3); N0=len(V); F=grid(nv+1,nu+1); th=np.arctan2(V[:,0],-(V[:,1]+.045)); o=add(np.concatenate([V,V+[0,.0022,0]]),F+[tuple(i+N0 for i in f_[::-1]) for f_ in F],FLAP,REDS,None,uv+uv); W=skw(V,th*0-.35); setw(o,np.concatenate([W,W])); o=tube(np.concatenate([m[3:,0],m[-1,1:],m[3:-1,-1][::-1]]),.0020,5,SASH,'#7c2320'); setw(o,skw(co(o),np.full(len(co(o)),-.35)))
grp('shirt')
# ===== quần phồng =====
for s in (1,-1):
    n=64; zz=np.concatenate([np.linspace(.98,.52,24),np.linspace(.50,.385,14),[.378,.370,.360]]); V=[];uv=[]
    for z in zz:
        cx=lerp(z,[.98,.80,.70,.50,.36],[.070,.090,.105,.128,.129]); hw=lerp(z,[.98,.85,.70,.58,.50,.44,.41,.39,.375,.36],[.074,.092,.099,.103,.107,.103,.094,.080,.068,.062]); cy=lerp(z,[.98,.80,.6,.40,.30],[-.045,-.028,-.004,.012,.018]); hd=lerp(z,[.98,.85,.70,.58,.50,.44,.41,.39,.375,.36],[.088,.100,.108,.116,.120,.116,.106,.090,.074,.066])
        for j in range(n): b=j/n*2*np.pi; g=ss(.52,.41,z)*ss(.372,.392,z); f_=1+.045*g*math.sin(b*14+s)+.026*ns(np.array([[math.cos(b)*1.7+s,math.sin(b)*1.7,z*7]]),1)[0]*ss(.38,.47,z)+.03*g*ns(np.array([[math.cos(b)*4+s,math.sin(b)*4,z*9]]),1)[0]; V.append((s*max(.0,cx+hw*math.cos(b)*f_),cy+hd*math.sin(b)*f_,z)); uv.append((b*.09,z))
    F=grid(len(zz),n,False,True); add(V,F if s<0 else [f_[::-1] for f_ in F],BRN,'#6e2a25',None,uv)
    # ủng: ống da
    cc=lambda z:(s*lerp(z,[.40,.10],[.129,.124]),lerp(z,[.40,.10],[.018,.030])); rr=lambda z:lerp(z,[.41,.36,.28,.20,.12,.09],[.070,.069,.064,.056,.0505,.051]); V=[];uv=[]; zz=np.linspace(.400,.085,44)
    for z in zz:
        for j in range(48): b=j/48*2*np.pi; w=.0022*math.sin(z*150+2*math.sin(b+s))*ss(.24,.13,z)+.0016*ns(np.array([[math.cos(b)*3+s,math.sin(b)*3,z*20]]),1)[0]; r_=rr(z)+w; x,y=cc(z); V.append((x+r_*math.cos(b),y+r_*1.05*math.sin(b),z)); uv.append((b*.05,z))
    F=grid(len(zz),48,False,True); add(V,F if s<0 else [f_[::-1] for f_ in F],WRP,LB,None,uv)
    for z,rx,cl in ((.300,.0052,REDS),(.172,.0046,REDS),(.160,.0044,REDS)): # dây đỏ buộc ủng
        x,y=cc(z); ring([(x+(rr(z)+.0125*(z>.2)+.004)*math.cos(b),y+(rr(z)+.0125*(z>.2)+.004)*1.05*math.sin(b),z+.004*math.sin(b*2)) for b in np.linspace(0,6.283,40,endpoint=False)],rx,TAS,cl,None,7,60)
    # giày
    ys=np.linspace(0,1,34); xc=s*.127; yy=lambda q:.104-.272*q; wd=lambda q:.0540*np.power(np.clip(1-abs(2*q-1.0)**np.where(q<.5,3.2,3.4),0,1),.42)*np.interp(q,[0,.2,.45,.70,.9,1],[.86,.86,.90,1.06,1.06,1.0]); ht=lambda q:np.interp(q,[0,.04,.2,.38,.48,.60,.75,.88,.96,1],[.080,.110,.112,.112,.104,.086,.072,.064,.052,.036]); V=[];uv=[];n=30
    for q_ in ys:
        q_=.004+.992*q_; w=float(wd(q_)); h_=float(ht(q_))
        for j in range(n+1): b=j/n*np.pi; c_=math.cos(b); e_=math.sin(b); pw=np.interp(q_,[0,.4,.6,1],[.55,.55,.72,.8]); shrink=np.interp(q_,[0,.35,.55,1],[.18,.16,.10,0]); V.append((xc+w*(np.sign(c_)*abs(c_)**.8)*(1-shrink*e_**2),yy(q_),.022+(h_-.022)*e_**pw+.0015*math.sin(q_*60)*ss(.45,.52,q_)*ss(.70,.60,q_)*e_)); uv.append((q_*.27,b*.05))
    ob=fixn(add(V,grid(34,n+1)+[tuple(range(n+1)),tuple(33*(n+1)+i for i in range(n+1))],WRP,'#443227',None,uv)); BSH=BV(ob)
    for q_ in (.47,.70): tube([np.array(BSH.ray_cast(Vector((xc+x_*.052,yy(q_)-.02*abs(x_)*0,.2)),Vector((0,0,-1)),1)[0] or (xc+x_*.052,yy(q_),.03))+[0,0,.0005] for x_ in np.linspace(-.86,.86,15)],.0024,5,WRP,'#33261e')
    qs=np.concatenate([np.linspace(0,1,30),np.linspace(1,0,30)]); so=np.array([(xc+(1 if i<30 else -1)*(float(wd(.004+.992*q_))+.0045),yy(q_)+(.005 if q_==0 else -.005 if q_==1 else 0)) for i,q_ in enumerate(qs)]); V=[];pr=[(-.004,.0005),(0,.002),(.0012,.013),(0,.0250),(-.004,.0275)]
    for x,y in so:
        d_=np.array([x,y])-np.array([xc,np.clip(y,-.11,.05)]); d_=d_/(np.linalg.norm(d_)+1e-9)
        for a_,z in pr: V.append((x+d_[0]*a_,y+d_[1]*a_,z))
    ob=fixn(add(V,grid(60,5,True,False)+[tuple(i*5 for i in range(60)),tuple(i*5+4 for i in range(60))],SOLE,'#4a3a2b',None,[(i*.01,0) for i in range(len(V))])); ob.data.set_sharp_from_angle(angle=.9)
    for i in range(7): rbox((xc,.080-.036*i,.0012),(.043*float(np.interp(i,[0,1,3,5,6],[.8,.92,.95,1.05,.85])),.0125,.0032),.0012,SOLE,'#3a2d22',None,n=2)
    G.setdefault('pants',[]).extend(P); P.clear()
    # vành đồng miệng ủng + giáp ống chân
    x0,y0=cc(.385); V=[];uv=[]; pr=[(.352,.004),(.354,.0095),(.362,.0110),(.398,.0125),(.408,.0115),(.411,.006),(.404,.0)]
    for z,o_ in pr:
        for j in range(49): b=j/48*2*np.pi; V.append((x0+(rr(z)+o_)*math.cos(b),y0+(rr(z)+o_)*1.05*math.sin(b),z)); uv.append((j/48*2.2,(z-.352)*2.4))
    K='L' if s>0 else 'R'; kw={'k'+K:1.}; one(fixn(add(V,grid(len(pr),49),EMB,'#6c5038',None,uv)),**kw)
    for z in (.358,.404): one(ring([(x0+(rr(z)+.0125)*math.cos(b),y0+(rr(z)+.0125)*1.05*math.sin(b),z) for b in np.linspace(0,6.283,40,endpoint=False)],.0032,METAL,GO,None,6,60),**kw)
    na,nb_=18,18; m=np.zeros((na+1,nb_+1,3)); uv=[]
    for i in range(na+1):
        q=i/na; 
        for j in range(nb_+1): a=j/nb_*2-1; z=.352-.205*q-.018*(1-a*a)*q+.0*a; b=-math.pi/2+a*(1.25-.18*q); x,y=cc(z); r_=rr(z)+.0065+.005*(1-abs(a))**1.3; m[i,j]=(x+r_*math.cos(b),y+r_*1.05*math.sin(b),z); uv.append((a*.5+.5,q*.95))
    nr=nrm_(m); nr=nr*np.sign(((m-np.array([x0,y0,.25]))*nr*[1,1,0]).sum(2).mean()); o,rim=slab(m,nr,.0040,EMB,BZ,uv); one(o,**kw); one(tube(np.concatenate([rim,rim[:1]]),.0036,6,METAL,GO,cap=False),**kw)
    x,y=cc(.300); bk_=np.array([x+s*(rr(.300)+.016),y+.004,.300]) # nơ đỏ bên ngoài
    for dx,dz in ((.030,.012),(-.030,.010),(.022,-.030),(-.018,-.034)): one(tube(smoothp([bk_,bk_+[s*.006,dx*.6,dz*1.1+(.006 if dz>0 else 0)],bk_+[s*.004,dx,dz],bk_+([0,dx*.4,0] if dz>0 else [s*.003,dx*1.1,dz*1.5])],10),.0032,6,TAS,REDS),**kw)
    one(lat(bk_,[(.0005,-.007),(.007,-.005),(.0085,0),(.007,.005),(.0005,.007)],TAS,REDS,None,12,(s,0,0)),**kw); grp('props')
# ===== kiếm chéo sau hông =====
i0=len(P); hs=lambda x,z:max(r.y for r in [b_.ray_cast(Vector((x,.8,z)),Vector((0,-1,0)),1)[0] for b_ in TSB+[SB]] if r is not None); A0=np.array([.125,hs(.10,1.02)+.030,1.045]); A1=np.array([-.085,hs(-.07,.70)+.030,.665]); ax=A1-A0; Ls=np.linalg.norm(ax); ax/=Ls; sd=np.cross(ax,[0,1,0]); sd/=np.linalg.norm(sd); fl=np.cross(sd,ax)
def sect(prof,kind,col,k=20): # tiết diện dẹt dọc kiếm
    V=[];uv=[]
    for t_,w,h_ in prof:
        for j in range(k+1): b=j/k*6.28318; c_,s_=math.cos(b),math.sin(b); V.append(A0+ax*t_+sd*w*np.sign(c_)*abs(c_)**.55+fl*h_*np.sign(s_)*abs(s_)**.75); uv.append((j/k*.5,t_))
    return fixn(add(V,grid(len(prof),k+1)+[tuple(range(k)),tuple((len(prof)-1)*(k+1)+i for i in range(k))],kind,col,None,uv))
sect([(t_,.0245-.003*t_/Ls,.0115) for t_ in np.linspace(.012,Ls-.03,20)],WRP if 0 else LEA,'#3e2a20'); sect([(Ls-.045,.0235,.0125),(Ls-.043,.0255,.0145),(Ls-.006,.0245,.0140),(Ls,.0215,.0115)],EMB,GO); sect([(.0,.0255,.013),(.002,.0275,.0150),(.036,.0272,.0148),(.038,.0250,.013)],EMB,GO); sect([(.115,.0255,.0130),(.117,.0272,.0148),(.135,.0270,.0146),(.137,.0250,.013)],METAL,GO)
sect([(-.030,.012,.010),(-.028,.040,.0135),(-.020,.050,.0150),(-.010,.043,.0155),(-.003,.026,.0135),(.0,.024,.012)],EMB,'#b38b4a'); 
for s_ in (1,-1): c_=A0+ax*-.017+sd*s_*.050; lat(c_,[(.0005,-.011),(.009,-.008),(.012,0),(.009,.008),(.0005,.011)],METAL,'#b38b4a',None,14,fl)
sect([(t_,.0125+.0014*math.sin(t_*50),.0105) for t_ in np.linspace(-.150,-.030,18)],LEA,'#33231b'); 
for k_ in range(2): a_=np.linspace(0,1,70); tube([A0+ax*(-.034-.112*q)+sd*.0140*math.cos(q*30*(1 if k_ else -1)+k_)+fl*.0120*math.sin(q*30*(1 if k_ else -1)+k_) for q in a_],.0024,5,ROPE,'#6a4a30')
lat(A0+ax*-.150,[(.0005,-.034),(.010,-.033),(.0165,-.026),(.0185,-.017),(.0165,-.008),(.0140,-.002),(.0125,.004)],METAL,'#b38b4a',None,24,ax)
for t_ in (.055,.16): p=A0+ax*t_; tube(smoothp([p+fl*.010,p*.5+around(math.pi-.35 if t_<.1 else math.pi+.05,1.045,.012)[0]*.5+[0,.012,.01],around(math.pi-.35 if t_<.1 else math.pi+.05,1.055,.006)[0]],10),.0038,6,LEA,'#5a3a28')
w=skw(np.array([[0,0,.90]]),np.array([math.pi-.25]))[0]*.55; w[bi['hips']]+=1-w.sum()
for ob in P[i0:]: setw(ob,np.tile(w,(len(ob.data.vertices),1)))
# khoá đai trước: mặt đồng
p,_=around(.30,1.072,.004); d=np.array([math.sin(.30),-math.cos(.30),0]); lat(p,[(.030,-.004),(.031,.004),(.027,.008),(.024,.0055),(.012,.0095),(.0005,.0115)],DSC,GO,'spine',32,d)
# ===== mũ trụ =====
HC=np.array([0,.002,1.668]); RX,RY,RZ=.0985,.1200,.1120; hd='head'; tilt=lambda b:.012*math.cos(b) # b=0 trước
rimz=lambda b:1.678+.004*math.cos(b)-.020*(1-math.cos(b))*.5
def hm(b,z,off=0): # vỏ mũ
    k=max(0,1-((z-HC[2])/RZ)**2)**.5 if z>HC[2] else 1.; return np.array([(RX*k+off)*math.sin(b),HC[1]-(RY*k+off)*math.cos(b),z])
V=[];uv=[]; n=72; nz_=26
for i in range(nz_+1):
    for j in range(n+1): b=j/n*2*np.pi; q=i/nz_; z0=rimz(b); z=z0+(HC[2]+RZ*.992-z0)*math.sin(q*1.571); rib=.0022*max(0,math.cos(b*4))**12*ss(1,.7,q); V.append(hm(b,z,rib)); uv.append((j/n*3.0,q*.62))
fixn(add(V,grid(nz_+1,n+1),EMB,'#665140',hd,uv)); V2=[HC+(np.array(p)-HC)*.955 for p in V[:(n+1)*8]]; o=add(V2,[f[::-1] for f in grid(8,n+1)],LEA,'#2a1e17',hd); 
for a in range(8): tube([hm(a*math.pi/4,rimz(a*math.pi/4)+(HC[2]+RZ*.985-rimz(a*math.pi/4))*math.sin(q*1.571),.0025) for q in np.linspace(.12,.97,20)],.0034,6,METAL,GO,hd)
V=[];uv=[] # đai mũ
pr=[(-.004,.0005),(-.005,.0060),(.000,.0085),(.016,.0088),(.031,.0080),(.036,.0050),(.037,.0)]
for dz,o_ in pr:
    for j in range(n+1): b=j/n*2*np.pi; V.append(hm(b,rimz(b)+dz,o_)); uv.append((j/n*4.4,dz*3.1+.02))
fixn(add(V,grid(len(pr),n+1),EMB,'#866940',hd,uv))
for dz,r_ in ((-.002,.0040),(.034,.0034)): ring([hm(b,rimz(b)+dz,.0075) for b in np.linspace(0,6.283,72,endpoint=False)],r_,METAL,'#b38b4a',hd,7,90,0)
V=[];uv=[] # vành che trán
for i in range(5):
    q=i/4
    for j in range(33): a=j/32*2-1; b=a*.98; V.append(hm(b,rimz(b)-.001-.010*q,.006+.020*q*(1-a*a)**.6)); uv.append((a*1.1,.1))
m=np.array(V).reshape(5,33,3); o,rim=slab(m,np.tile([0,0,1.],(5,33,1)),.0034,EMB,'#745931',uv); one(o,head=1.); one(tube(np.concatenate([rim,rim[:1]]),.0024,6,METAL,GO,cap=False),head=1.)
# ngù trước: phiến lửa
f0=hm(0,rimz(0)+.012,.012); nu=16; out=[]
for a in np.linspace(0,1,41): t_=a*2*np.pi; r_=.021+.0055*abs(math.sin(t_*2.5+.785)); y_=math.cos(t_); out.append((math.sin(t_)*r_*(1.0 if y_<.2 else 1-.75*(y_-.2)),y_*r_*(1.0 if y_<0 else 1.95)))
for sc,dy,cl in ((1.,0,'#a9833f'),(.66,-.006,'#a98244')):
    fr=[f0+np.array([x*sc,dy-.004-.004*0,z*sc+.018]) for x,z in out[:-1]]; bk=[p+np.array([0,.007,0]) for p in fr]; k=len(fr); c0=f0+np.array([0,dy-.009,.020]); add(fr+bk+[c0],[(i,(i+1)%k,2*k) for i in range(k)]+[((i+1)%k,i,k+i,k+(i+1)%k) for i in range(k)],METAL,cl,hd)
lat(f0+[0,-.013,.016],[(.0005,.006),(.005,.0045),(.0075,.001),(.0078,-.004)],GOURD,'#8e1f1c',hd,16,(0,-1,0))
# che tai + che gáy
for s in (1,-1):
    na,nb_=16,10; m=np.zeros((na+1,nb_+1,3)); uv=[]
    for i in range(na+1):
        q=i/na
        for j in range(nb_+1): a=j/nb_*2-1; b=s*(1.62-.12*q+a*.36*(1-.60*q**1.6)); z=rimz(b)+.004-.098*q-.004*(1-a*a)*q; p=hm(b,max(z,1.60),.0050); k=ss(1.655,1.58,z)*.012; p[0]-=s*k; p[2]=z; m[i,j]=p; uv.append((a*.5+.5,q*.75))
    nr=nrm_(m); nr=nr*np.sign((nr[...,0]*s).mean()); o,rim=slab(m,nr,.0042,EMB,'#745931',uv); one(o,head=1.); one(tube(np.concatenate([rim,rim[:1]]),.0033,6,METAL,GO,cap=False),head=1.)
na,nb_=10,36; m=np.zeros((na+1,nb_+1,3)); uv=[]
for i in range(na+1):
    q=i/na
    for j in range(nb_+1): a=j/nb_*2-1; b=math.pi+a*1.10; z=rimz(b)+.004-.056*q*(1-.25*a*a); m[i,j]=hm(b,z,.0045+.026*q**1.4); uv.append((a*1.4,q*.42))
nr=nrm_(m); nr=nr*np.sign((nr[...,1]).mean()); o,rim=slab(m,nr,.0040,EMB,'#6b5333',uv); one(o,head=1.); one(tube(np.concatenate([rim,rim[:1]]),.0033,6,METAL,GO,cap=False),head=1.)
# chóp mũ
lat((0,.008,HC[2]+RZ-.006),[(.034,-.006),(.036,.0),(.030,.006),(.021,.010),(.0185,.016),(.0215,.021),(.0195,.026),(.0165,.030),(.0185,.044),(.0235,.049),(.0225,.054),(.017,.056)],METAL,'#b38b4a',hd,30,(0,.10,1))
grp('props')
P.append(arm); bpy.data.objects.remove(B); P.clear()
for n,l in G.items():
    bpy.ops.object.select_all(action='DESELECT'); [o_.select_set(True) for o_ in l]; bpy.context.view_layer.objects.active=l[0]; bpy.ops.object.join(); o_=bpy.context.object; o_.name=n; print('PART',n,len(o_.data.vertices),sum(len(f_.vertices)-2 for f_ in o_.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('b.blend'))
