import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from rig import *; import random
fresh(); R=random.Random(5); D=bpy.data.objects
LEA,ROPE,MAT,GOURD,METAL=range(5); PUR,SKF,SLV,GOLD,SASH,BRN,WRP,SOLE,PAPER,FLAP,TAS=range(10,21); P=[]; G={}
exec(open('hp.py',encoding='utf8').read())
S5=577.; F5=lambda u,v:((u-325)/S5,(988-v)/S5); PU='#43375a'; GO='#c08a2c'; BR='#43322b'
def grp(n): G.setdefault(n,[]).extend(P); P.clear()
def setw(o,W):
    for j in np.nonzero(W.sum(0)>1e-6)[0]:
        g=o.vertex_groups.get(BN[j]) or o.vertex_groups.new(name=BN[j])
        for i in np.nonzero(W[:,j]>1e-4)[0]: g.add([int(i)],float(W[i,j]),'REPLACE')
    return o
def BV(o): bpy.context.view_layer.update(); return BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
def lerp(z,Z,X): i=np.argsort(Z); return np.interp(z,np.array(Z)[i],np.array(X)[i])
# ===== người mẫu nữ -> tư thế trong ảnh =====
B=body(['GEO-body_female_stylized'])[0]; B.location=(0,0,0); a=co(B)
src=[];dst=[]
def lm(p,q):
    for s in ((1,-1) if p[0] else (1,)): src.append((p[0]*s,p[1],p[2])); dst.append((q[0]*s,q[1],q[2]))
for p,q in (((.125,.012,1.245),J['uL']),((.243,.022,1.03),J['fL']),((.322,-.014,.875),J['hL']),((.337,-.03,.745),(.342,-.022,.745)),((0,-.03,1.32),(0,-.032,1.372)),((0,.035,1.32),(0,.034,1.378)),((.045,0,1.32),(.045,0,1.376)),((.088,-.05,1.02),(.086,-.045,1.10)),((0,-.116,1.02),(0,-.112,1.10)),((0,.018,1.02),(0,.030,1.10)),((.055,-.122,1.15),(.053,-.124,1.222)),((.104,-.03,1.14),(.102,-.03,1.215)),((0,.060,1.17),(0,.056,1.24)),((.135,-.02,.86),(.128,-.02,.90)),((0,-.11,.80),(0,-.11,.85)),((0,.07,.85),(0,.07,.88)),((.09,.0,.46),(.105,.010,.46)),((.07,.0,.09),(.118,.032,.09))): lm(p,q)
s_=np.array(src);d_=np.array(dst)-s_; K=np.linalg.norm(s_[:,None]-s_[None],axis=2); A=np.concatenate([s_,np.ones((len(s_),1))],1); M=np.block([[K,A],[A.T,np.zeros((4,4))]])+0; C=np.linalg.solve(M+np.eye(len(M))*1e-9,np.concatenate([d_,np.zeros((4,3))]))
a=a+np.concatenate([np.linalg.norm(a[:,None]-s_[None],axis=2),a,np.ones((len(a),1))],1)@C; setco(B,a)
S,E,H=[np.array(J[k]) for k in ('uL','fL','hL')]; dA=(E-S)/np.linalg.norm(E-S); dF=(H-E)/np.linalg.norm(H-E)
def part(name,keep):
    o=B.copy(); o.data=B.data.copy(); o.name=name; bpy.context.scene.collection.objects.link(o); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if not keep(f.calc_center_median())],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); return o
mx=lambda c:np.array([abs(c.x),c.y,c.z])
# tay trần
arm=part('body',lambda c:c.z>.66 and abs(c.x)>.17 and (mx(c)-E)@dF>-.06 and c.z<1.12)
aq_=co(arm).copy(); exec(open('curl.py',encoding='utf8').read()); curl(arm)
# ===== thân áo: nở từ người mẫu =====
CUFF=.262; o=part('tunic',lambda c:(c.z>1.045 and c.z<1.372 and abs(c.x)<.125) or (abs(c.x)>=.10 and (c.z>1.1 or abs(c.x)>.165) and c.z>1.0 and (mx(c)-S)@dA<CUFF+.01 and c.z<1.40))
bm=bmesh.new(); bm.from_mesh(o.data); 
for s in (1,-1):
    n_=Vector((s*dA[0],dA[1],dA[2])); c_=Vector((s*S[0],S[1],S[2]))+n_*CUFF; fs=[f for f in bm.faces if s*f.calc_center_median().x>.135]; ge=fs+list({e for f in fs for e in f.edges})+list({v for f in fs for v in f.verts}); bmesh.ops.bisect_plane(bm,geom=ge,plane_co=c_,plane_no=n_,dist=1e-5); bmesh.ops.delete(bm,geom=[f for f in bm.faces if s*f.calc_center_median().x>.135 and (f.calc_center_median()-c_).dot(n_)>0],context='FACES')
bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True,smooth=.0); bm.to_mesh(o.data); bm.free()
p=co(o); e=np.empty(len(o.data.edges)*2,np.int64); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); dg=np.bincount(e.ravel(),minlength=len(p)); bd=np.zeros(len(p),bool); ec=np.zeros(len(e),int)
bm=bmesh.new(); bm.from_mesh(o.data); bd=np.array([v.is_boundary for v in bm.verts]); bm.free()
def lp(p,k,w=.5):
    for _ in range(k): S1=np.zeros_like(p); np.add.at(S1,e[:,0],p[e[:,1]]); np.add.at(S1,e[:,1],p[e[:,0]]); q=S1/dg[:,None]; p=np.where(bd[:,None],p,p+(q-p)*w)
    return p
p=lp(p,14); setco(o,p); nr=np.empty(len(p)*3,np.float32); o.data.vertex_normals.foreach_get('vector',nr); nr=nr.reshape(-1,3).astype(float)
q=np.stack([abs(p[:,0]),p[:,1],p[:,2]],1); t=(q-S)@dA; isA=ss(-.03,.05,t)*ss(.0,.03,q[:,0]-np.interp(q[:,2],[1.0,1.2,1.3,1.36],[.118,.112,.100,.11])); ax_=S+np.clip(t,0,.4)[:,None]*dA; rad=q-ax_; rl=np.linalg.norm(rad,axis=1)[:,None]; rdir=rad/np.maximum(rl,1e-6)
off=.0055+.003*ss(1.08,1.2,p[:,2])*(1-isA); p2=p+nr*off[:,None]
r_t=np.interp(t,[0,.05,.12,.20,CUFF],[.046,.045,.046,.052,.060]); ang=np.arctan2(q[:,1]-ax_[:,1],(q[:,2]-ax_[:,2])*.4+(q[:,0]-ax_[:,0])); tube_=ax_+rdir*(r_t*(1+.035*np.sin(ang*3+1)*ss(.1,.26,t)))[:,None]; tube_[:,0]*=np.sign(p[:,0]); k=(ss(.03,.13,t)*isA)[:,None]; p2=p2*(1-k)+tube_*k
f=.0030*ns(p2*np.array([1,1,.6]),26)*isA+.0035*(ss(1.17,1.10,p2[:,2])*(1-isA))*ns(p2*np.array([1.5,1.5,.5]),30); p2+=nr*f[:,None]; rc=np.hypot(p2[:,0],p2[:,1]+.008); wn=ss(1.332,1.348,p2[:,2])*(abs(p2[:,0])<.1); fs_=1+(np.minimum(1,.050/np.maximum(rc,1e-6))-1)*wn; p2[:,0]*=fs_; p2[:,1]=(p2[:,1]+.008)*fs_-.008; setco(o,p2); smooth(o)
kd=np.zeros((len(p),4),np.float32); kd[:,0]=PUR; kd[:,3]=1; sl=(isA>.5)&(t>.10); kd[sl,0]=SLV; kd[sl,1]=(.5+.5*np.sin(np.arctan2(-(q[:,0]-ax_[:,0])*1.0+0,-(q[:,1]-ax_[:,1]))))[sl]; kd[sl,2]=(CUFF-t)[sl]
for nm,arr in (('col',np.concatenate([np.tile(srgb(PU),(len(p),1)),np.ones((len(p),1))],1)),('kd',kd)): c=o.data.color_attributes.new(nm,'FLOAT_COLOR','POINT'); c.data.foreach_set('color',arr.astype(np.float32).ravel())
P.append(o); TB=BV(o)
def loop(sel,off=0): # nối mép hở thành vòng
    bm=bmesh.new(); bm.from_mesh(o.data); es=[e_ for e_ in bm.edges if e_.is_boundary and sel((e_.verts[0].co+e_.verts[1].co)/2)]; nb={}
    for e_ in es:
        for a_,b_ in (tuple(e_.verts),tuple(e_.verts)[::-1]): nb.setdefault(a_.index,[]).append(b_.index)
    st_=next(iter(nb)); L=[st_]; pr=None
    while True:
        nx=[v for v in nb[L[-1]] if v!=pr and (v not in L[1:])]; 
        if not nx: break
        pr=L[-1]; 
        if nx[0]==st_: break
        L.append(nx[0])
    r=[np.array(bm.verts[i].co) if 0 else np.array(o.data.vertices[i].co) for i in L]; bm.free(); return np.array(r)
def ring(p,r,kind=GOLD,col=GO,bone=None,k=7,n=96):
    p=np.asarray(p,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.concatenate([p,p[:1]]),axis=0),axis=1))]); pp=np.concatenate([p,p[:1]]); s=np.linspace(0,L[-1],n,endpoint=False); q=np.stack([np.interp(s,L,pp[:,i]) for i in range(3)],1)
    for _ in range(3): q=(np.roll(q,1,0)+2*q+np.roll(q,-1,0))/4
    return tube(np.concatenate([q,q[:1]]),r,k,kind,col,bone,cap=False)
for s in (1,-1): ring(loop(lambda c:s*c.x>.16 and c.z<1.15),.0038)
# cổ đứng
def collar():
    n=72; V=[];m=7; ph=np.linspace(-np.pi,np.pi,n+1); top=lambda f:1.334+(.072+.003*np.cos(np.pi-abs(f)))*np.sin(np.clip((abs(f)-.03)/1.30,0,1)*np.pi/2)**.85; bot=lambda f:np.interp(abs(f),[0,.6,1.6,3.15],[1.324,1.330,1.334,1.338]); C=[]
    for i in range(m):
        q=i/(m-1)
        for f in ph: z=bot(f)*(1-q)+top(f)*q; k=np.clip((z-1.335)/.071,0,1); rx=.0585-.0105*k; yf=-.060+.0125*k; yb=.048-.004*k; V.append((rx*math.sin(f)*(1+.02*math.cos(2*f)),(yf+yb)/2-(yb-yf)/2*math.cos(f),z))
    add(V,grid(m,n+1),PUR,PU,'chest',np.stack([np.tile(ph*.055,m),np.repeat(np.arange(m)/m*.05,n+1)],1)); T=np.array(V[-(n+1):]); i0=n//2; seq=np.concatenate([T[i0:-1],T[:i0+1]]); seq[0,0]+=.0012; seq[-1,0]-=.0012; tube(seq,.0034,7,GOLD,GO,'chest'); return
collar()
def onf(x,z,off=.0,bv=TB,s=-1): r=bv.ray_cast(Vector((x,s*.5,z)),Vector((0,-s,0)),1); return np.array(r[0])+np.array(r[1])*off if r[0] else np.array([x,s*.1,z])
cl=[(325,221),(318,228),(311,235),(299,248),(287,266),(279,287),(276,312),(277,345)]; cp=smoothp([(*F5(u,v),0) for u,v in cl],44); tube([onf(x,z,.0012) for x,z,_ in cp],.0031,7,GOLD,GO)
for u,v in ((324.5,217.5),(311,232.5),(299,247.5)): # khuy tết
    x,z=F5(u,v); c0=onf(x,z,.005); 
    if v<220: c0=onf(x,1.328,.006)
    for s in (1,-1):
        pts=[]; 
        for a_ in np.linspace(0,2*np.pi,14): dx=s*(.0145+.0065*math.cos(a_)); dz=.0036*math.sin(a_)-s*dx*0; w=onf(c0[0]+dx,c0[2]+dz-abs(dx)*.06,.0035); pts.append(w)
        tube(pts,.0019,6,GOLD,GO,cap=False); tube([c0,onf(c0[0]+s*.008,c0[2],.0040)],.0030,6,GOLD,GO)
    lathe_=[(math.sin(a_)*.0052,-math.cos(a_)*.0052) for a_ in np.linspace(.05,3.09,8)]; V=[c0+np.array([r_*math.cos(b_),h_*.75-.0008,r_*math.sin(b_)]) for r_,h_ in lathe_ for b_ in np.arange(10)*.6283]; add(V,grid(8,10,False,True),GOLD,GO)
# ===== tà váy =====
Zs=[1.05,1.036,.967,.846,.672,.499,.42]; HW=[.094,.097,.126,.165,.204,.250,.266]; YF=[-.126,-.129,-.137,-.143,-.151,-.163,-.166]; YB=[.036,.040,.064,.100,.140,.176,.186]
tp=lambda t:np.radians(57+0*t); tb=lambda z:np.radians(lerp(z,[1.04,.42],[65,48])); slit=lambda z:lerp(z,[1.05,.80,.74,.60,.42],[0,0,.07,.18,.235])
def hem(th): # th 0..pi
    b=np.pi-th; 
    if th<=np.radians(57): return np.interp(th,[.235,np.radians(57)],[.421,.476])
    if b<=np.radians(48): return np.interp(b,[0,np.radians(48)],[.421,.476])
    return .492-.006*math.sin((th-1)*2)
def skp(th,z,o_=0.):
    hw,yf,yb=lerp(z,Zs,HW),lerp(z,Zs,YF),lerp(z,Zs,YB); yc=(yf+yb)/2; hd=(yb-yf)/2; g=ss(.98,.5,z); fo=.0075*g*np.sin(th*5+1.1)+.005*g*np.sin(th*11+z*4)+.003*g*np.sin(th*19+2); return np.array([(hw+o_+fo)*math.sin(th),yc-(hd+o_+fo)*math.cos(th),z])
def sheet(f0,f1,nu,nv,kind,off,s,uvf): # f0,f1: góc biên theo z
    V=[];uv=[];TH=[]
    for i in range(nv+1):
        for j in range(nu+1):
            a_=j/nu; z=1.05-.5*i/nv
            for _ in range(5): th=f0(z)+(f1(z)-f0(z))*a_; z=1.05+(hem(th)-1.05)*i/nv
            V.append(skp(s*th,z,off)*np.array([1,1,1])); TH.append(s*th); uv.append(uvf(a_,th,z))
    F=grid(nv+1,nu+1); F=F if s<0 else [f_[::-1] for f_ in F]; V=np.array(V); ob=add(V,F,kind,PU,None,uv); setw(ob,skw(V,np.array(TH))); m=V.reshape(nv+1,nu+1,3); T=np.array(TH).reshape(nv+1,nu+1); return m,T
def trim(p,th,r=.0036): p=np.asarray(p); q=smoothp(p,len(p)*2) ; o_=tube(q,r,7,GOLD,GO); TT=np.interp(np.linspace(0,1,len(q)),np.linspace(0,1,len(th)),th); setw(o_,skw(co(o_),np.repeat(TT,7))); return o_
for s in (1,-1):
    m,T=sheet(slit,tp,30,46,SKF,.0045,s,lambda a_,th,z:(a_,z-hem(th))); ed=np.concatenate([m[19:,0],m[-1,1:],m[:-1,-1][::-1]]); et=np.concatenate([T[19:,0],T[-1,1:],T[:-1,-1][::-1]]); trim(ed,et)
    m,T=sheet(lambda z:np.radians(50),lambda z:np.pi-tb(z)+.10,26,40,PUR,0.,s,lambda a_,th,z:(th*.2,z)); trim(m[-1],T[-1])
    m,T=sheet(lambda z:np.pi-tb(z),lambda z:np.pi,30,44,SKF,.0045,s,lambda a_,th,z:(1-a_ if 1 else 0,z-hem(th))); ed=np.concatenate([m[:,0],m[-1,1:]]); trim(ed,np.concatenate([T[:,0],T[-1,1:]]))
for o_ in P: pass
SKB=[BV(o_) for o_ in P if len(o_.data.vertices)>800]; grp('shirt')
# ===== quần phồng, xà cạp, giày =====
for s in (1,-1):
    n=60; zz=np.concatenate([np.linspace(.96,.45,24),np.linspace(.435,.318,14),[.312,.306,.300,.290]]); V=[];uv=[]
    for z in zz:
        cx=lerp(z,[.96,.80,.70,.50,.30],[.060,.078,.088,.108,.110]); hw=lerp(z,[.96,.85,.70,.55,.44,.378,.345,.325,.312,.300,.29],[.060,.076,.086,.091,.094,.091,.083,.070,.056,.0505,.0505]); cy=lerp(z,[.96,.80,.6,.40,.30],[-.045,-.030,.0,.018,.035]); hd=lerp(z,[.96,.85,.70,.55,.44,.378,.345,.325,.312,.300,.29],[.066,.078,.092,.104,.110,.108,.098,.080,.060,.0525,.0525])
        for j in range(n): b=j/n*2*np.pi; g=ss(.44,.33,z)*ss(.300,.318,z); f_=1+.045*g*math.sin(b*14+s)+.020*ns(np.array([[math.cos(b)*1.7+s,math.sin(b)*1.7,z*7]]),1)[0]*ss(.31,.40,z)+.03*g*ns(np.array([[math.cos(b)*4+s,math.sin(b)*4,z*9]]),1)[0]; V.append((s*max(.0,cx+hw*math.cos(b)*f_),cy+hd*math.sin(b)*f_,z)); uv.append((b*.09,z))
    F=grid(len(zz),n,False,True); add(V,F if s<0 else [f_[::-1] for f_ in F],BRN,BR,None,uv)
    cc=lambda z:(s*lerp(z,[.30,.13],[.110,.116]),lerp(z,[.30,.13],[.035,.032])); rr=lambda z:lerp(z,[.31,.26,.20,.13],[.0495,.050,.045,.0385])
    zz=np.linspace(.312,.137,40); V=[];uv=[]
    for z in zz:
        for j in range(44): b=j/44*2*np.pi; w=((z*46+b/6.283*s)%1); r_=rr(z)+.0016*w-.002*(z<.139); x,y=cc(z); V.append((x+r_*math.cos(b),y+r_*1.03*math.sin(b),z)); uv.append((b*.045,z))
    F=grid(len(zz),44,False,True); add(V,F if s<0 else [f_[::-1] for f_ in F],BRN,BR,None,uv)
    for zc,hh,ks in ((.251,.050,((.015,.07,.025),(-.014,-.07,.027),(.001,.03,.026))),(.180,.030,((.008,.06,.017),(-.008,-.06,.018),(0,.02,.015)))):
        for i,(dz,tl,wd) in enumerate(ks): # dải quấn chéo
            V=[];uv=[]; prof=[(-1,-.3),(-.92,.7),(-.4,1),(0,.75),(.4,1),(.92,.7),(1,-.3)]
            for j in range(48):
                b=j/48*2*np.pi; 
                for a_,h_ in prof: z=zc+dz+tl*.05*math.sin(b+s*.4+i*.3)*3+a_*wd*.5; z_=z; r_=rr(z_)+.0032+.0010*i+h_*.0030; x,y=cc(z_); V.append((x+r_*math.cos(b),y+r_*1.03*math.sin(b),z)); uv.append((b*.05,a_*wd*.5))
            F=grid(48,7,True,False); ob=add(V,F,WRP,'#a87434',None,uv); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    # giày vải: mặt cắt dọc theo y
    ys=np.linspace(0,1,34); xc=s*.121; yy=lambda q:.090-.241*q; wd=lambda q:.0465*np.power(np.clip(1-abs(2*q-1.0)**np.where(q<.5,3.2,3.4),0,1),.42)*np.interp(q,[0,.2,.45,.70,.9,1],[.82,.82,.88,1.05,1.05,1.0]); ht=lambda q:np.interp(q,[0,.04,.2,.38,.48,.60,.75,.88,.96,1],[.070,.088,.090,.092,.088,.074,.060,.052,.042,.028]); V=[];uv=[];n=30
    for q_ in ys:
        q_=.004+.992*q_; w=float(wd(q_)); h_=float(ht(q_))
        for j in range(n+1): b=j/n*np.pi; c_=math.cos(b); e_=math.sin(b); pw=np.interp(q_,[0,.4,.6,1],[.55,.55,.72,.8]); shrink=np.interp(q_,[0,.35,.55,1],[.36,.34,.12,0]); V.append((xc+w*(np.sign(c_)*abs(c_)**.8)*(1-shrink*e_**2),yy(q_),.018+(h_-.018)*e_**pw)); uv.append((q_*.24,b*.05))
    ob=add(V,grid(34,n+1)+[tuple(range(n+1)),tuple(33*(n+1)+i for i in range(n+1))],BRN,'#4c3d35',None,uv); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    BSH=BV(ob); t_=[(xc,yy(q_),float(ht(q_))+.0002) for q_ in np.linspace(.50,.985,16)]; tube(t_,.0016,5,BRN,'#3c2f28')
    op=[(xc+.034*math.cos(b),.040-.056*math.sin(b)*(1 if math.sin(b)>0 else .78),.0905-.004*max(0,math.sin(b))) for b in np.linspace(0,2*np.pi,33)[:-1]]; op=[np.array(BSH.find_nearest(Vector(p_))[0]) for p_ in op]; ring(op,.0030,BRN,'#3a2d26')
    qs=np.concatenate([np.linspace(0,1,30),np.linspace(1,0,30)]); so=np.array([(xc+(1 if i<30 else -1)*(float(wd(.004+.992*q_))+.0035),yy(q_)+(.004 if q_==0 else -.004 if q_==1 else 0)) for i,q_ in enumerate(qs)]); V=[];pr=[(-.004,.0005),(0,.002),(.0012,.011),(0,.0205),(-.004,.0225)]; ce=so.mean(0)
    for x,y in so:
        d_=np.array([x,y])-np.array([xc,np.clip(y,-.10,.045)]); d_=d_/(np.linalg.norm(d_)+1e-9)
        for a_,z in pr: V.append((x+d_[0]*a_,y+d_[1]*a_,z))
    ob=add(V,grid(60,5,True,False)+[tuple(i*5 for i in range(60)),tuple(i*5+4 for i in range(60))],SOLE,'#b59a72',None,[(i*.01,0) for i in range(len(V))]); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); ob.data.set_sharp_from_angle(angle=.9)
    # quấn cổ tay
    E1=E*np.array([s,1,1]); d1=dF*np.array([s,1,1]); e1=np.cross(d1,[0,1,0]); e1/=np.linalg.norm(e1); e2=np.cross(d1,e1); LF=np.linalg.norm(H-E); aq=co(arm); aq=aq[aq[:,0]*s>0]; ta=(aq-E1)@d1; tk=np.linspace(LF*.3,LF*1.02,16); ck=np.array([(lambda m_:(m_.min(0)+m_.max(0))/2)(aq[abs(ta-t_)<.012]) for t_ in tk]); ac=lambda t_:(lambda c_:c_+d1*(t_-(c_-E1)@d1))(np.array([np.interp(t_,tk,ck[:,i_]) for i_ in range(3)])); V=[];uv=[]
    for i in range(46):
        q_=i/45; t__=LF*(.38+.62*q_)
        for j in range(40): b=j/40*2*np.pi; w=(q_*6.5+b/6.283+.12*math.sin(b*2))%1; r_=np.interp(q_,[0,.5,1],[.0335,.030,.0262])+.0030*w-.006*(i in(0,45)); V.append(ac(t__)+(e1*math.cos(b)+e2*math.sin(b)*.95)*r_); uv.append((b*.03,t__))
    ob=add(V,grid(46,40,False,True),BRN,'#4a372c',None,uv); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
grp('pants')
# cổ chân trần
V=[]
for z in np.linspace(.165,.055,12):
    for j in range(32): b=j/32*2*np.pi; r_=lerp(z,[.165,.12,.085,.055],[.031,.0275,.030,.031]); V.append((.118+r_*.92*math.cos(b)+.004*math.exp(-((z-.088)/.012)**2)*abs(math.cos(b))*np.sign(math.cos(b)),.034+r_*1.12*math.sin(b),z))
V=np.array(V); F=grid(12,32,False,True)
me=arm.data; bm=bmesh.new(); bm.from_mesh(me)
for s in (1,-1): vs=[bm.verts.new(v*np.array([s,1,1])) for v in V]; [bm.faces.new([vs[i] for i in (f_ if s<0 else f_[::-1])]) for f_ in F]
bm.to_mesh(me); bm.free(); smooth(arm)
# ===== khăn lưng =====
n=110; m=30; V=[];uv=[]; zt,zb=1.122,1.032
for i in range(m+1):
    q=i/m; z0=zt+(zb-zt)*q
    for j in range(n):
        b=j/n*2*np.pi; z=z0+.006*math.sin(b+.6)*(1-abs(2*q-1)); hw=lerp(z0,[1.13,1.10,1.06,1.03],[.0935,.0955,.099,.104]); yf=lerp(z0,[1.13,1.08,1.03],[-.126,-.130,-.136]); yb=lerp(z0,[1.13,1.08,1.03],[.043,.046,.050]); f_=q*5+.55*math.sin(b*1+.4)+.35*math.sin(b*2+1)+.25*math.sin(b*3); w=abs(((f_)%1)-.5)*2; r_=.0060*(1-w**2.2)+.0065+.0012*math.sin(b*23+q*9)*.5-.007*(abs(2*q-1)**14); V.append(((hw+r_)*math.sin(b),(yf+yb)/2-((yb-yf)/2+r_)*math.cos(b),z)); uv.append((b*.12,f_*.018))
ob=add(V,[f_[::-1] for f_ in grid(m+1,n,False,True)],SASH,'#c99a2e',None,uv); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); Ws=np.zeros((len(V),len(BN))); zv=np.array(V)[:,2]; Ws[:,bi['spine']]=ss(1.05,1.11,zv); Ws[:,bi['hips']]=1-Ws[:,bi['spine']]; setw(ob,Ws); SB=BV(ob)
kx,kz=F5(371,373); kc=onf(kx,kz,.010,SB)
def blob(c,r,rot,bone,seed): # nút khăn
    V=[];uv=[]
    for i in range(17):
        for j in range(28): a_=i/16*np.pi; b=j/28*2*np.pi; d_=np.array([math.sin(a_)*math.cos(b),math.sin(a_)*math.sin(b),math.cos(a_)]); w=1+.10*math.sin(b*3+a_*4+seed)+.07*math.sin(a_*9+b*2); V.append(d_*np.array(r)*w); uv.append((b*.02,a_*.02))
    from mathutils import Euler; V=np.array(V)@np.array(Euler(rot).to_matrix()).T+c; ob=add(V,grid(17,28,False,True),SASH,'#c99a2e',bone,uv); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
blob(kc,(.019,.015,.021),(0,.3,0),'hips',0)
tb_=[kc+np.array([math.cos(a_)*.012-.002,-.0165*max(0,math.sin(a_))-.001,-.004+.022*math.cos(a_)]) for a_ in np.linspace(-.3,3.4,16)]; tube(tb_,.0105,10,SASH,'#cf9f32','hips',flat=.65)
def tail(L,Rr,y1,ph,nu=14,nv=46):
    L=smoothp([(*F5(u,v),0) for u,v in L],nv+1); Rr=smoothp([(*F5(u,v),0) for u,v in Rr],nv+1); V=[];uv=[]
    for i in range(nv+1):
        q=i/nv
        for j in range(nu+1): a_=j/nu; p_=L[i]*(1-a_)+Rr[i]*a_; x,z=p_[0],p_[1]; rs=[b_.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)),1)[0] for b_ in SKB]; ys_=[r.y for r in rs if r is not None and r.y<0]; yb_=min(ys_) if ys_ else -.15; yb_=min(yb_,-.152 if z<.95 else -.12); y=yb_-.007-y1*(.3+q)-.0065*math.sin(a_*9+ph+q*2)*ss(0,.25,q)*(1.3-q*.5)-.012*q*math.sin(q*4+ph); y=y*ss(0,.10,q)+(kc[1]-.004)*(1-ss(0,.10,q)); V.append((x,y,z)); uv.append((a_*.10,q*.5))
    V=np.array(V); ob=add(V,grid(nv+1,nu+1),SASH,'#cfa032',None,uv); m=V.reshape(nv+1,nu+1,3)
    # làm dày
    W=np.zeros((len(V),len(BN))); q=np.repeat(np.linspace(0,1,nv+1),nu+1); k2=ss(.40,.72,q); W[:,bi['sash']]=1-k2; W[:,bi['sash2']]=k2; setw(ob,W); ed=np.concatenate([m[4:,0],m[-1,1:],m[4:-1,-1][::-1]]); o_=tube(ed,.0020,6,SASH,'#b98622'); zq=co(o_); qq=np.interp(zq[:,2],m[:,nu//2,2][::-1],np.linspace(0,1,nv+1)[::-1]); W=np.zeros((len(zq),len(BN))); k2=ss(.40,.72,qq); W[:,bi['sash']]=1-k2; W[:,bi['sash2']]=k2; setw(o_,W)
tail([(368,374),(351,425),(322,490),(280,552),(228,600),(196,668)],[(375,376),(371,430),(352,500),(322,560),(282,606),(244,634)],.016,0.)
tail([(370,376),(360,440),(335,515),(300,580),(268,628),(247,670)],[(379,376),(385,440),(371,510),(346,570),(322,612),(299,650)],.004,2.)
# ===== quai túi, túi da =====
BT='bag'; fp=[(372,206),(357,238),(338,275),(319,314),(301,350),(290,378)]; bp=[(1176,206),(1200,255),(1226,312),(1258,365),(1284,398)]
both=[TB,SB]; near=lambda x,z,s:min((onf(x,z,.004,b_,s) for b_ in both if b_.ray_cast(Vector((x,s*.5,z)),Vector((0,-s,0)),1)[0]),key=lambda p_:p_[1]*-s,default=np.array([x,.015 if s>0 else -.12,z]))
pf=[near(*F5(u,v),-1) for u,v in smoothp([(u,v,0) for u,v in fp],26)[:,:2]]; pb=[near((1222-u)/S5,(988-v)/S5,1) for u,v in smoothp([(u,v,0) for u,v in bp],26)[:,:2]]
x0=F5(372,206)[0]; topz=TB.ray_cast(Vector((x0,-.0,1.6)),Vector((0,0,-1)),1)[0].z
sh=[]
for a_ in np.linspace(-.035,.030,9): r=TB.ray_cast(Vector((x0+.004,a_,1.6)),Vector((0,0,-1)),1); sh.append(np.array(r[0])+np.array([0,0,.004]))
bagc=np.array([-.160,-.112,.962]); yaw=math.radians(-42) # mặt túi hướng chéo ra trước-phải
path=np.array(pf[::-1]+sh+pb); 
for _ in range(10): path[1:-1]=(path[:-2]+2*path[1:-1]+path[2:])/4
ctr=np.array([0,-.035]); nrm=[]
for p_ in path: r=TB.find_nearest(Vector(p_)); r2=SB.find_nearest(Vector(p_)); r=r if r[3]<r2[3] else r2; nrm.append(np.array(r[1])); 
nrm=np.array(nrm)
for _ in range(12): nrm[1:-1]=(nrm[:-2]+nrm[1:-1]+nrm[2:])/3
nrm/=np.linalg.norm(nrm,axis=1)[:,None]
for i,p_ in enumerate(path):
    for b_ in both:
        r=b_.find_nearest(Vector(p_)); d_=(p_-np.array(r[0]))@np.array(r[1]) if r[3]<.03 else 9
        if d_<.0035: path[i]=p_=p_+np.array(r[1])*(.0035-d_)
strap(path,.0125,.0024,nrm,None,'#6b4430'); i=int(np.argmin(abs(path[:len(pf),2]-F5(318,315)[1]))); buckle(path[i]+nrm[i]*.005,nrm[i],np.cross(nrm[i],path[i+1]-path[i-1]),.0165,None)
from mathutils import Euler; Mb=np.array(Euler((0,0,yaw)).to_matrix()); tw=lambda q:np.asarray(q,float)*1.13@Mb.T+bagc
def bx(c,h,rd,kind,col,mod=None,n=10): return rbox(tw(c),tuple(1.13*k_ for k_ in h),rd,kind,col,BT,rot=(0,0,yaw),n=n,mod=mod)
def bagm(V): z=V[:,2]/.075; V=V.copy(); V[:,0]*=1+.10*np.clip(-z,0,1)-.06*np.clip(z,0,1); V[:,1]*=1+.35*(1-z*z)*np.where(V[:,1]<0,1,.4); V+=.0018*ns(V,40)[:,None]; return V
bx((0,0,-.012),(.066,.030,.072),.026,LEA,'#4b3226',bagm,16)
# nắp túi: vỏ cong từ sau vòng qua trên xuống trước
W0=.073; pr=[(.030,.045),(.024,.066),(.004,.072),(-.018,.068),(-.034,.052),(-.0415,.030),(-.0450,.006),(-.0455,-.010),(-.0450,-.018)]; pr=smoothp([(a_,b_,0) for a_,b_ in pr],26); V=[];uv=[]; nu=24
for lay in (0,1):
    for i,(y,z,_) in enumerate(pr):
        q=i/25
        for j in range(nu+1): a_=j/nu*2-1; dn=ss(.72,1,q)*(abs(a_)**5)*.016; w=W0*(1-.03*q); V.append(tw((a_*w,y+(.0035*lay)+.010*abs(a_)**4*(q>.3),z+dn-.004*abs(a_)**6))); uv.append((j/nu,q))
k=26*(nu+1); F=grid(26,nu+1); F=F+[tuple(k+i for i in f_[::-1]) for f_ in F]; rim=[j for j in range(nu+1)]+[i*(nu+1)+nu for i in range(1,26)]+[25*(nu+1)+j for j in range(nu-1,-1,-1)]+[i*(nu+1) for i in range(24,0,-1)]; F+=[(rim[i],rim[(i+1)%len(rim)],k+rim[(i+1)%len(rim)],k+rim[i]) for i in range(len(rim))]
ob=add(V,F,FLAP,'#5a3b2b',BT,uv); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); fl=np.array(V[:k]).reshape(26,nu+1,3)
ed=np.concatenate([fl[8:,1],fl[-2,2:-2],fl[8:,-2][::-1]]); nf=Mb@np.array([0,-1,0]); st(ed+nf*.0012,nf,BT,.0095); tube(np.concatenate([fl[2:,0],fl[-1,1:-1],fl[2:,-1][::-1]]),.0022,6,LEA,'#3f291f',BT)
for x in (-.036,.036): pp=[tw((x*(1+.10*max(0,-z/.07)),-.0425*(1 if z>-.055 else .88)-.003,z)) for z in np.linspace(-.012,-.076,12)]; strap(pp,.0075,.0018,nf,BT,'#5f3f2d')
pp=[tw((0,-.0495-.001*i,z)) for i,z in enumerate(np.linspace(.004,-.052,10))]; strap(pp,.0090,.0022,nf,BT,'#63422f'); buckle(tw((0,-.0535,-.022)),nf,Mb@np.array([1,0,0]),.0145,BT)
# nối quai vào túi
for A_,xx in ((path[0],.062),(path[-1],-.055)):
    q_=np.array([A_,A_*.45+tw((xx,.012,.07))*.55+np.array([0,0,.006]),tw((xx,.004,.060)),tw((xx,.0,.03))]); strap(smoothp(q_,14),.0110,.0022,Mb@np.array([np.sign(xx)*.2,-1 if xx>0 else 1,0]),BT,'#6b4430',False)
# cuộn giấy
sc=np.array([*F5(265,362),0]); sc=np.array([sc[0]-.012,-.108,sc[1]+.010]); axs=np.array([.12,.10,1.]); axs/=np.linalg.norm(axs); e1=np.cross(axs,[0,1,0]); e1/=np.linalg.norm(e1); e2=np.cross(axs,e1); V=[];uv=[]
for i,(t__,r_) in enumerate([(-.055,.0185),(.052,.0190),(.0535,.0180),(.0535,.0150),(.045,.0140),(.050,.0125),(.052,.0110),(.052,.0085),(.040,.0075)]):
    for j in range(30): b=j/30*2*np.pi; V.append(sc+axs*t__+(e1*math.cos(b)+e2*math.sin(b))*r_*(1+.03*math.sin(b*2))); uv.append((t__,b*.02))
ob=add(V,grid(9,30,False,True),PAPER,'#cdb48a','bag',uv); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); ob.data.set_sharp_from_angle(angle=.8); ring([sc+axs*-.012+(e1*math.cos(b)+e2*math.sin(b))*.0200 for b in np.arange(24)/24*6.283],.0016,LEA,'#5a3420','bag',5,40)
# bầu nước tròn
gc=np.array([F5(291,482)[0]-.004,-.192,F5(291,482)[1]])
def lat(c,pr,kind,col,bone,k=28):
    V=[(c[0]+r_*math.cos(b),c[1]+r_*math.sin(b),c[2]+z) for r_,z in pr for b in np.arange(k)/k*6.28318]; return add(V,grid(len(pr),k,False,True),kind,col,bone,[(z,b) for _,z in pr for b in range(k)])
lat(gc,[(.0005,-.0335),(.013,-.0330),(.0145,-.0305),(.021,-.0255),(.0285,-.015),(.0325,0),(.0295,.014),(.022,.0245),(.0135,.0295),(.0115,.034),(.0110,.040),(.0118,.044),(.0095,.050),(.004,.053),(.0005,.0535)],GOURD,'#8a4f26','bag')
ring([gc+np.array([.0332*math.cos(b),.0332*math.sin(b),0]) for b in np.arange(32)/32*6.283],.0013,LEA,'#7a4a28','bag',5,48)
for a_ in (0,1.047,2.094): ring([gc+np.array([math.cos(a_)*math.cos(b)*.0328,math.sin(a_)*math.cos(b)*.0328,math.sin(b)*.0325]) for b in np.arange(36)/36*6.283],.0012,LEA,'#7a4a28','bag',5,48)
ring([gc+np.array([.0128*math.cos(b),.0128*math.sin(b),.031]) for b in np.arange(20)/20*6.283],.0022,LEA,'#7a4a28','bag',5,30)
hk=near(*F5(303,430),-1)+np.array([0,-.008,0]); tube(smoothp([gc+[0,0,.050],gc*.5+hk*.5+[.004,-.004,.02],hk],12),.0018,6,LEA,'#8a5530','bag')
tp_=[near(*F5(u,v),-1)+np.array([0,-.004,0]) for u,v in ((303,430),(320,416),(338,403),(356,390))]; SK0=lambda p_:p_
for i,p_ in enumerate(tp_):
    r=[b_.ray_cast(Vector((p_[0],-.6,p_[2])),Vector((0,1,0)),1)[0] for b_ in SKB+[SB]]; p_[1]=min(q_.y for q_ in r if q_ is not None)-.005
strap(smoothp(tp_,14),.0062,.0018,(0,-1,.1),'hips','#6b4430',False)
# tua đỏ
t0=tw((-.070,-.010,.010)); t1=t0+np.array([-.006,-.006,-.030]); tube([t0,t1],.0012,5,LEA,'#6a3c24','bag')
for i in range(3): lat(t1+np.array([0,0,-.011*i]),[(math.sin(a_)*.0062,math.cos(a_)*.0058) for a_ in np.linspace(.05,3.09,8)][::-1],GOURD,'#6b3a22','bag',12)
tc=t1+np.array([0,0,-.032]); lat(tc,[(.0062,-.008),(.0068,0),(.004,.006),(.0005,.007)],TAS,'#8e3626','bag',12)
for i in range(22): a_=i*2.4; r_=.0058*math.sqrt((i+.5)/22); tube([tc+np.array([math.cos(a_)*r_,math.sin(a_)*r_,-.006]),tc+np.array([math.cos(a_)*r_*1.4,math.sin(a_)*r_*1.4,-.028]),tc+np.array([math.cos(a_)*r_*1.9,math.sin(a_)*r_*1.9,-.050-.003*(i%3)])],.0013,4,TAS,'#9a3c2a','bag')
# khăn buộc tóc
bc=np.array([-.020,.062,1.648]); ax=np.array([-.30,.62,.75]); ax/=np.linalg.norm(ax); e1=np.cross(ax,[1,0,0]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); V=[];uv=[]
for i in range(19):
    q=i/18*2-1
    for j in range(48): b=j/48*2*np.pi; f_=(q*1.6+.35*math.sin(b+1)+.2*math.sin(2*b))%1; r_=.0325+.0045*(1-(abs(f_-.5)*2)**2.4)-.007*abs(q)**10+.002*q; V.append(bc+ax*(q*.0185+.003*math.sin(b))+(e1*math.cos(b)+e2*math.sin(b))*r_); uv.append((b*.03,q*.02))
ob=add(V,grid(19,48,False,True),SASH,'#c99a2e','head',uv); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
grp('props')
bpy.data.objects.remove(B)
for n,l in G.items():
    bpy.ops.object.select_all(action='DESELECT'); [o_.select_set(True) for o_ in l]; bpy.context.view_layer.objects.active=l[0]; bpy.ops.object.join(); o_=bpy.context.object; o_.name=n; print('PART',n,len(o_.data.vertices),sum(len(f_.vertices)-2 for f_ in o_.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('b.blend'))
