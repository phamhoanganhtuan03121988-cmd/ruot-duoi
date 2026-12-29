import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from rig import *; import random
fresh(); R=random.Random(5); D=bpy.data.objects
LEA,ROPE,MAT,GOURD,METAL=range(5); PUR,SKF,SLV,GOLD,SASH,BRN,WRP,SOLE,PAPER,FLAP,TAS=range(10,21); CRM=21; P=[]; G={}
exec(open('hp.py',encoding='utf8').read())
S5=577.; F5=lambda u,v:((u-325)/S5,(988-v)/S5); PU='#666541'; GO='#4e4d31'; BR='#4a3a33'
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
r_t=np.interp(t,[0,.05,.12,.20,CUFF],[.046,.045,.044,.0445,.0455]); ang=np.arctan2(q[:,1]-ax_[:,1],(q[:,2]-ax_[:,2])*.4+(q[:,0]-ax_[:,0])); tube_=ax_+rdir*(r_t*(1+.035*np.sin(ang*3+1)*ss(.1,.26,t)))[:,None]; tube_[:,0]*=np.sign(p[:,0]); k=(ss(.03,.13,t)*isA)[:,None]; p2=p2*(1-k)+tube_*k
f=.0030*ns(p2*np.array([1,1,.6]),26)*isA+.0035*(ss(1.17,1.10,p2[:,2])*(1-isA))*ns(p2*np.array([1.5,1.5,.5]),30); p2+=nr*f[:,None]; rc=np.hypot(p2[:,0],p2[:,1]+.008); wn=ss(1.332,1.348,p2[:,2])*(abs(p2[:,0])<.1); fs_=1+(np.minimum(1,.050/np.maximum(rc,1e-6))-1)*wn; p2[:,0]*=fs_; p2[:,1]=(p2[:,1]+.008)*fs_-.008; setco(o,p2); smooth(o)
kd=np.zeros((len(p),4),np.float32); kd[:,0]=PUR; kd[:,3]=1; sl=(isA>.5)&(t>.10); kd[sl,0]=CRM; kd[sl,1]=(.5+.5*np.sin(np.arctan2(-(q[:,0]-ax_[:,0])*1.0+0,-(q[:,1]-ax_[:,1]))))[sl]; kd[sl,2]=(CUFF-t)[sl]
for nm,arr in (('col',np.concatenate([np.where(sl[:,None],np.array(srgb('#b3a684')),np.array(srgb(PU))),np.ones((len(p),1))],1)),('kd',kd)): c=o.data.color_attributes.new(nm,'FLOAT_COLOR','POINT'); c.data.foreach_set('color',arr.astype(np.float32).ravel())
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
for s in (1,-1):
    S1,d1=S*np.array([s,1,1]),dA*np.array([s,1,1]); e1=np.cross(d1,[0,1,0]); e1/=np.linalg.norm(e1); e2=np.cross(d1,e1); V=[];uv=[]; n=56; prof=[(.036,.0445),(.055,.049),(.085,.0525),(.115,.0555),(.145,.0590),(.170,.0625),(.1715,.0610),(.150,.0560),(.110,.050)]
    for i,(t_,r_) in enumerate(prof):
        for j in range(n): b=j/n*2*np.pi; g_=ss(.05,.17,t_); w=1+g_*(.050*math.sin(b*3+1+s)+.028*math.sin(b*7+2)); V.append(S1+d1*(t_+.010*g_*math.sin(b+1))+(e1*math.cos(b)+e2*math.sin(b))*r_*w); uv.append((j/n,.172-t_ if i<6 else -1))
    ob=add(V,grid(len(prof),n,False,True),SLV,PU,None,uv); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    V=[];uv=[]; pr=[(.206,.0455),(.208,.0515),(.216,.0545),(.232,.0555),(.247,.0550),(.257,.0520),(.260,.0470),(.256,.0415),(.235,.0390)] # gấu xắn
    for t_,r_ in pr:
        for j in range(n): b=j/n*2*np.pi; w=1+.022*math.sin(b*4+t_*60)+.015*math.sin(b*9+s); V.append(S1+d1*(t_+.004*math.sin(b*2+s))+(e1*math.cos(b)+e2*math.sin(b))*r_*w); uv.append((j/n,t_))
    ob=add(V,grid(len(pr),n,False,True),CRM,'#c2b494',None,uv); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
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
# ===== tà váy =====
Zs=[1.05,1.036,.967,.846,.672,.499,.42]; HW=[.094,.097,.128,.170,.212,.252,.266]; YF=[-.126,-.129,-.139,-.153,-.168,-.176,-.178]; YB=[.036,.040,.064,.100,.140,.176,.186]
tp=lambda t:np.radians(57+0*t); tb=lambda z:np.radians(lerp(z,[1.04,.42],[65,48])); slit=lambda z:lerp(z,[1.05,.80,.74,.60,.42],[0,0,.07,.18,.235])
HD=.075
def hem(th): return hem0(th)+HD
def hem0(th): # th 0..pi
    b=np.pi-th; 
    if th<=np.radians(57): return np.interp(th,[.235,np.radians(57)],[.421,.476])
    if b<=np.radians(48): return np.interp(b,[0,np.radians(48)],[.421,.476])
    return .492-.006*math.sin((th-1)*2)
def skp(th,z,o_=0.):
    hw,yf,yb=lerp(z,Zs,HW),lerp(z,Zs,YF),lerp(z,Zs,YB); yc=(yf+yb)/2; hd=(yb-yf)/2; g=ss(.98,.5,z); fo=.0125*g*np.sin(th*5+1.1)+.0085*g*np.sin(th*11+z*4)+.004*g*np.sin(th*19+2); return np.array([(hw+o_+fo)*math.sin(th),yc-(hd+o_+fo)*math.cos(th),z])
def sheet(f0,f1,nu,nv,kind,off,s,uvf): # f0,f1: góc biên theo z
    V=[];uv=[];TH=[]
    for i in range(nv+1):
        for j in range(nu+1):
            a_=j/nu; z=1.05-.5*i/nv
            for _ in range(5): th=f0(z)+(f1(z)-f0(z))*a_; z=1.05+(hem(th)-1.05)*i/nv
            V.append(skp(s*th,z,off)*np.array([1,1,1])); TH.append(s*th); uv.append(uvf(a_,th,z))
    F=grid(nv+1,nu+1); F=F if s<0 else [f_[::-1] for f_ in F]; V=np.array(V); ob=add(V,F,kind,PU,None,uv); setw(ob,skw(V,np.array(TH))); m=V.reshape(nv+1,nu+1,3); T=np.array(TH).reshape(nv+1,nu+1); return m,T
def trim(p,th,r=.0028): p=np.asarray(p); q=smoothp(p,len(p)*2) ; o_=tube(q,r,7,GOLD,GO); TT=np.interp(np.linspace(0,1,len(q)),np.linspace(0,1,len(th)),th); setw(o_,skw(co(o_),np.repeat(TT,7))); return o_
for s in (1,-1):
    m,T=sheet(slit,tp,30,46,SKF,.0045,s,lambda a_,th,z:(a_,z-hem(th))); ed=np.concatenate([m[19:,0],m[-1,1:],m[:-1,-1][::-1]]); et=np.concatenate([T[19:,0],T[-1,1:],T[:-1,-1][::-1]]); trim(ed,et)
    m,T=sheet(lambda z:np.radians(50),lambda z:np.pi-tb(z)+.10,26,40,PUR,0.,s,lambda a_,th,z:(th*.2,z)); trim(m[-1],T[-1])
    m,T=sheet(lambda z:np.pi-tb(z),lambda z:np.pi,30,44,SKF,.0045,s,lambda a_,th,z:(1-a_ if 1 else 0,z-hem(th))); ed=np.concatenate([m[:,0],m[-1,1:]]); trim(ed,np.concatenate([T[:,0],T[-1,1:]]))
HD=.215
for s in (1,-1): # lớp phủ ngắn, vạt sau lệch
    HD=.215 if s>0 else .245
    m,T=sheet(lambda z:np.radians(74),lambda z:np.pi-.10*ss(.98,.6,z)*(s<0),40,34,SKF,.0125,s,lambda a_,th,z:(1-a_,z-hem(th))); ed=np.concatenate([m[4:,0],m[-1,1:],m[4:-1,-1][::-1]]); trim(ed,np.concatenate([T[4:,0],T[-1,1:],T[4:-1,-1][::-1]]),.0024)
HD=.075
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
    F=grid(len(zz),44,False,True); add(V,F if s<0 else [f_[::-1] for f_ in F],BRN,'#48462f',None,uv)
    for hd_ in (1,-1): # dây quấn chéo chữ X
        p_=[];n_=[]
        for q_ in np.linspace(0,1,100): b=hd_*(q_*2.5*2*np.pi)+s*.5+(0 if hd_>0 else .3); z=.296-.150*q_; r_=rr(z)+.0036+(.0016 if hd_>0 else 0); x,y=cc(z); p_.append((x+r_*math.cos(b),y+r_*1.03*math.sin(b),z)); n_.append((math.cos(b),math.sin(b),0))
        strap(p_,.0060,.0022,n_,None,'#96794a',False)
    for zc in (.298,.146): x,y=cc(zc); ring([(x+(rr(zc)+.0045)*math.cos(b),y+(rr(zc)+.0045)*1.03*math.sin(b),zc) for b in np.arange(40)/40*6.283],.0050,WRP,'#a08350')
    # giày vải: mặt cắt dọc theo y
    ys=np.linspace(0,1,34); xc=s*.121; yy=lambda q:.090-.241*q; wd=lambda q:.0465*np.power(np.clip(1-abs(2*q-1.0)**np.where(q<.5,3.2,3.4),0,1),.42)*np.interp(q,[0,.2,.45,.70,.9,1],[.82,.82,.88,1.05,1.05,1.0]); ht=lambda q:np.interp(q,[0,.04,.2,.38,.48,.60,.75,.88,.96,1],[.070,.088,.090,.092,.088,.074,.060,.052,.042,.028]); V=[];uv=[];n=30
    for q_ in ys:
        q_=.004+.992*q_; w=float(wd(q_)); h_=float(ht(q_))
        for j in range(n+1): b=j/n*np.pi; c_=math.cos(b); e_=math.sin(b); pw=np.interp(q_,[0,.4,.6,1],[.55,.55,.72,.8]); shrink=np.interp(q_,[0,.35,.55,1],[.36,.34,.12,0]); V.append((xc+w*(np.sign(c_)*abs(c_)**.8)*(1-shrink*e_**2),yy(q_),.018+(h_-.018)*e_**pw)); uv.append((q_*.24,b*.05))
    ob=add(V,grid(34,n+1)+[tuple(range(n+1)),tuple(33*(n+1)+i for i in range(n+1))],BRN,'#463b38',None,uv); bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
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
# ===== khăn lưng nâu, dây đỏ =====
def fixn(ob): bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return ob
n=120; m=34; V=[];uv=[]; zt,zb=1.142,1.030
for i in range(m+1):
    q=i/m; z0=zt+(zb-zt)*q
    for j in range(n):
        b=j/n*2*np.pi; z=z0+.006*math.sin(b+.6)*(1-abs(2*q-1)); hw=lerp(z0,[1.15,1.10,1.06,1.03],[.0955,.0965,.100,.105]); yf=lerp(z0,[1.15,1.08,1.03],[-.127,-.131,-.137]); yb=lerp(z0,[1.15,1.08,1.03],[.045,.048,.052]); f_=q*5.5+.45*math.sin(b+.4)+.30*math.sin(b*2+1)+.2*math.sin(b*3); w=abs(((f_)%1)-.5)*2; r_=.0055*(1-w**2.2)+.0065-.007*(abs(2*q-1)**14); V.append(((hw+r_)*math.sin(b),(yf+yb)/2-((yb-yf)/2+r_)*math.cos(b),z)); uv.append((b*.12,f_*.018))
ob=fixn(add(V,grid(m+1,n,False,True),SASH,'#54403a',None,uv)); Ws=np.zeros((len(V),len(BN))); zv=np.array(V)[:,2]; Ws[:,bi['spine']]=ss(1.05,1.11,zv); Ws[:,bi['hips']]=1-Ws[:,bi['spine']]; setw(ob,Ws); SB=BV(ob)
def around(th,z,off): # điểm trên khăn lưng theo góc
    d=np.array([math.sin(th),-math.cos(th),0]); c=np.array([0,-.042,z]); r=SB.ray_cast(Vector(c+d*.5),Vector(-d),.5); return (np.array(r[0]) if r[0] else c+d*.11)+d*off,d
for k_ in range(2):
    p_=[around(t_,1.078+.012*math.sin(t_*(1+k_)+k_*2)+.010*k_,.0035)[0] for t_ in np.linspace(0,2*np.pi,72,endpoint=False)]; o_=tube(np.array(p_+[p_[0]]),.0040,7,ROPE,'#8a3a2c','hips',cap=False)
kc,kd_=around(math.pi+.62,1.074,.010) # nút dây đỏ sau hông phải
def ball(c,r,rot,kind,col,bone,seed=0,na=16,nb_=24,am=1.):
    V=[];uv=[]
    for i in range(na+1):
        for j in range(nb_): a_=i/na*np.pi; b=j/nb_*2*np.pi; d_=np.array([math.sin(a_)*math.cos(b),math.sin(a_)*math.sin(b),math.cos(a_)]); w=1+am*(.10*math.sin(b*3+a_*4+seed)+.07*math.sin(a_*9+b*2)); V.append(d_*np.array(r)*w); uv.append((b*.02,a_*.02))
    from mathutils import Euler; V=np.array(V)@np.array(Euler(rot).to_matrix()).T+c; ob=fixn(add(V,grid(na+1,nb_,False,True),kind,col,bone,uv)); return ob
ball(kc,(.011,.009,.012),(0,.3,0),ROPE,'#8a3a2c','hips')
def rig_at(obs,th,z,mix=.75): # đồ đeo hông đi theo tà váy
    w=skw(np.array([[0,0,z]]),np.array([th]))[0]*mix; w[bi['hips']]+=1-w.sum()
    for ob in obs: ob.vertex_groups.clear(); setw(ob,np.tile(w,(len(ob.data.vertices),1)))
def skirt_y(x,z,s=1): # mặt ngoài cùng của tà sau
    r=[b_.ray_cast(Vector((x,s*.6,z)),Vector((0,-s,0)),1)[0] for b_ in SKB+[SB]]; r=[q.y*s for q in r if q is not None]; return s*max(r) if r else s*.06
def lat(c,pr,kind,col,bone,k=28,ax=None,uvs=(1,1)):
    ax=np.array(ax if ax is not None else (0,0,1.),float); ax/=np.linalg.norm(ax); e1=np.cross(ax,[0,1,0] if abs(ax[1])<.9 else [1,0,0]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); L=np.concatenate([[0],np.cumsum([math.hypot(pr[i+1][0]-pr[i][0],pr[i+1][1]-pr[i][1]) for i in range(len(pr)-1)])])
    V=[];uv=[]
    for (r_,z),l_ in zip(pr,L):
        for j in range(k+1): b=j/k*6.28318; V.append(np.array(c)+ax*z+(e1*math.cos(b)+e2*math.sin(b))*r_); uv.append((j/k*uvs[0],l_*uvs[1]))
    return fixn(add(V,grid(len(pr),k+1),kind,col,bone,uv))
# ---- túi da sau hông trái
i0=len(P); x0,z0=.066,.945; y0=skirt_y(x0,z0+.02)+.004; yaw=math.radians(180+22); from mathutils import Euler; Mb=np.array(Euler((math.radians(-10),0,yaw)).to_matrix()); bagc=np.array([x0,y0+.022,z0]); tw=lambda q:np.asarray(q,float)*.86@Mb.T+bagc
def bagm(V): z=V[:,2]/.06; V=V.copy(); V[:,0]*=1+.08*np.clip(-z,0,1)-.05*np.clip(z,0,1); V[:,1]*=1+.30*(1-z*z)*np.where(V[:,1]<0,1,.3); V+=.0016*ns(V,40)[:,None]; return V
rbox(tw((0,0,-.012)),(.052,.021,.050),.018,LEA,'#5a3a2b',None,rot=(math.radians(-10),0,yaw),n=14,mod=bagm)
W0=.064; pr=smoothp([(a_,b_,0) for a_,b_ in [(.026,.030),(.020,.050),(.002,.056),(-.016,.052),(-.028,.038),(-.0335,.018),(-.0365,-.004),(-.0370,-.016),(-.0365,-.022)]],24); V=[];uv=[]; nu=22
for lay in (0,1):
    for i,(y,z,_) in enumerate(pr):
        q=i/23
        for j in range(nu+1): a_=j/nu*2-1; dn=ss(.72,1,q)*(abs(a_)**5)*.014; V.append(tw((a_*W0*(1-.03*q),y-.0035*lay-.004*(q>.3),z+dn-.004*abs(a_)**6))); uv.append((j/nu,q))
k=24*(nu+1); F=grid(24,nu+1); F=F+[tuple(k+i for i in f_[::-1]) for f_ in F]; rim=list(range(nu+1))+[i*(nu+1)+nu for i in range(1,24)]+[23*(nu+1)+j for j in range(nu-1,-1,-1)]+[i*(nu+1) for i in range(22,0,-1)]; F+=[(rim[i],rim[(i+1)%len(rim)],k+rim[(i+1)%len(rim)],k+rim[i]) for i in range(len(rim))]
fixn(add(V,F,LEA,'#6b4634',None,uv)); fl=np.array(V[k:]).reshape(24,nu+1,3); nf=Mb@np.array([0,-1,0]); ed=np.concatenate([fl[8:,1],fl[-2,2:-2],fl[8:,-2][::-1]]); st(ed+nf*.0008,nf,None,.0085); tube(np.concatenate([fl[2:,0],fl[-1,1:-1],fl[2:,-1][::-1]]),.0019,6,LEA,'#452b20',None)
strap([tw((0,-.0445-.0006*i,z)) for i,z in enumerate(np.linspace(.012,-.040,10))],.0078,.0018,nf,None,'#744d38'); lat(tw((0,-.0535,-.020)),[(.0005,.004),(.004,.0035),(.0058,.0015),(.0062,-.001)],METAL,'#b0904e',None,14,nf)
for xx in (-.040,.040): strap(smoothp([around(math.pi-.55+xx*3,1.052,.004)[0],tw((xx,.024,.060)),tw((xx,.012,.030))],10),.0072,.0018,Mb@np.array([0,1.,0])*-1,None,'#6b4634',False)
rig_at(P[i0:],math.pi-.55,.93)
# ---- túi vải thắt dây sau hông phải
i0=len(P); x0,z0=-.058,.935; y0=skirt_y(x0,z0)+.034; c0=np.array([x0,y0,z0]); V=[];uv=[]
for i,(r_,z) in enumerate(smoothp([(a_,b_,0) for a_,b_ in [(.001,-.052),(.022,-.050),(.034,-.036),(.0365,-.014),(.031,.008),(.019,.026),(.0105,.036),(.0115,.041),(.019,.054),(.0205,.060)]],30)[:,:2]):
    g_=ss(-.02,.03,z)
    for j in range(40): b=j/40*2*np.pi; w=1+.13*g_*math.sin(b*9+z*20)+.04*math.sin(b*3+z*40); V.append(c0+np.array([r_*w*math.cos(b),r_*w*math.sin(b)*.82,z])); uv.append((b*.03,z))
fixn(add(V,grid(30,40,False,True),FLAP,'#a08a70',None,uv)); tube([c0+np.array([.0125*math.cos(b),.0108*math.sin(b),.037+.001*math.sin(b*2)]) for b in np.linspace(0,2*np.pi,25)],.0026,6,ROPE,'#8a3a2c',None,cap=False); lat(c0+[0,0,.052],[(.0005,0),(.017,.001)],FLAP,'#4d4032',None,20)
tube(smoothp([c0+[.004,.010,.038],c0*.5+kc*.5+[.004,.010,.02],kc],12),.0024,6,ROPE,'#8a3a2c',None); tube(smoothp([c0+[-.006,.011,.038],c0+[-.012,.018,.020],c0+[-.008,.030,-.004]],10),.0020,6,ROPE,'#8a3a2c',None); tube(smoothp([c0+[.004,.011,.038],c0+[.012,.020,.022],c0+[.013,.029,.004]],10),.0020,6,ROPE,'#8a3a2c',None)
rig_at(P[i0:],math.pi+.5,.93)
# ---- ống tre bên hông phải
i0=len(P); t_=math.pi+1.18; c0=around(t_,.955,0)[0]; c0=np.array([-.158,.040,.965]); ax=np.array([.16,-.08,1.]); BM='#a8843e'
lat(c0,[(.0005,-.062),(.0205,-.062),(.0225,-.060),(.0230,-.056),(.0215,-.052),(.0212,-.020),(.0226,-.016),(.0226,-.012),(.0212,-.008),(.0212,.030),(.0232,.034),(.0238,.036),(.0238,.056),(.0220,.060),(.010,.062),(.0095,.069),(.0005,.070)],GOURD,BM,None,24,ax)
for z in (-.047,.014,.032): lat(c0,[(.0212,z-.004),(.0238,z-.003),(.0238,z+.003),(.0212,z+.004)],LEA,'#5a3b28',None,24,ax)
d0=np.array([math.sin(t_),-math.cos(t_),0]); axn=ax/np.linalg.norm(ax); tube(smoothp([c0+axn*.033+d0*.024,c0+axn*.066+d0*.026,c0+axn*.095+d0*.008,around(t_,1.066,.006)[0]],14),.0022,6,LEA,'#5a3b28',None); tube(smoothp([c0+axn*-.046+d0*.024,c0+axn*-.075+d0*.028,c0+axn*-.100+d0*.026],8),.0018,6,LEA,'#5a3b28',None); tc=c0+axn*-.104+d0*.026
for i in range(16): a_=i*2.4; r_=.0055*math.sqrt((i+.5)/16); tube([tc+np.array([math.cos(a_)*r_*.6,math.sin(a_)*r_*.6,0]),tc+np.array([math.cos(a_)*r_*1.8,math.sin(a_)*r_*1.8,-.030-.003*(i%3)])],.0016,4,TAS,'#7a5236',None)
rig_at(P[i0:],math.pi+1.2,.93)
# ---- khăn đỏ nâu có tua bên hông trái, thả xuống sau
def drape(th0,th1,z1,off,ph,nu=20,nv=44,col='#84382c'):
    V=[];uv=[];Q=[]
    for i in range(nv+1):
        q=i/nv; wd=.30+.70*ss(0,.45,q); tm=(th0+th1)/2+.22*q
        for j in range(nu+1):
            a_=j/nu; th=tm+(a_-.5)*(th1-th0)*wd; z=1.072+(z1-1.072)*q-.018*(a_-.5)*q; p=skp(th,min(z,1.045),0); d=np.array([math.sin(th),-math.cos(th),0]); b0=around(th,1.075,.006)[0]; k=ss(.0,.13,q); f=.0085*math.sin(a_*13+ph+q*1.5)*(1-.45*q)+.010*q*math.sin(q*5+ph); pp=p+d*(off+f+.012*q); pp[2]=z; V.append(b0*np.array([1,1,0])*(1-k)+pp*np.array([1,1,0])*k+np.array([0,0,z])); uv.append((a_*.12,q*.45)); Q.append(q)
    V=np.array(V); m=V.reshape(nv+1,nu+1,3); Q=np.array(Q)
    def ww(o_,q): W=np.zeros((len(q),len(BN))); k2=ss(.30,.70,q); k0=ss(.0,.12,q); W[:,bi['hips']]=1-k0; W[:,bi['sash']]=k0*(1-k2); W[:,bi['sash2']]=k0*k2; return setw(o_,W)
    F=grid(nv+1,nu+1); N0=len(V); d2=V-np.array([0,.0,0]); inn=V+np.stack([-np.sin((th0+th1)/2)*np.ones(N0)*.002,np.cos((th0+th1)/2)*np.ones(N0)*.002,np.zeros(N0)],1); ob=add(np.concatenate([V,inn]),[f_[::-1] for f_ in F]+[tuple(i+N0 for i in f_) for f_ in F],SASH,col,None,uv+uv); ww(ob,np.concatenate([Q,Q]))
    ed=np.concatenate([m[5:,0],m[-1,1:],m[5:-1,-1][::-1]]); o_=tube(ed,.0018,5,SASH,col); ww(o_,np.clip((1.072-co(o_)[:,2])/(1.072-z1),0,1))
    for i in range(34): # tua
        a_=(i+.5)/34*nu; j=int(a_); p=m[-1,j]*(1-a_+j)+m[-1,min(nu,j+1)]*(a_-j); L=.026+.006*R.random(); o_=tube([p+[0,0,.002],p+[R.uniform(-.002,.002),R.uniform(-.002,.002),-L*.5],p+[R.uniform(-.004,.004),R.uniform(-.004,.004),-L]],[.0013,.0015,.0008],4,SASH,'#8f4436'); ww(o_,np.ones(len(o_.data.vertices)))
drape(1.62,2.42,.640,.018,.4); drape(1.95,2.62,.760,.030,2.2,18,34,'#7a3227')
# ===== gùi tre =====
BZ=.985; TH_=.262; ax=np.array([0,.17,1.]); ax/=np.linalg.norm(ax); BC=np.array([0,.160,BZ]); CH='chest'; TAN='#94703f'
br=lambda q:.090+.036*q**.8+.004*math.sin(q*3.1)
pr=[(br(q),q*TH_) for q in np.linspace(0,1,26)]
V=[];uv=[]; k=64; e1=np.array([1.,0,0]); e2=np.cross(ax,e1); bk=lambda b,r,h:BC+ax*h+(e1*math.cos(b)*1.06+e2*math.sin(b)*.94)*r
def shell(pr,kind,col,uvk=1.):
    V=[];uv=[]
    for r_,h_ in pr:
        for j in range(k+1): b=j/k*6.28318; V.append(bk(b,r_,h_)); uv.append((j/k,h_/TH_*uvk))
    return V,uv
V,uv=shell(pr,0,0); fixn(add(V,grid(26,k+1),MAT,TAN,CH,uv)); V,uv=shell([(br(1)-.004,TH_),(br(.85)-.004,TH_*.85),(.0005,TH_*.83)],0,0); add(V,grid(3,k+1),SOLE,'#3b2f1c',CH,uv); V,uv=shell([(br(0),0),(.0005,.004)],0,0); fixn(add(V,grid(2,k+1),SOLE,'#6b4a28',CH,uv))
def hoop(h,r,w,col=TAN,tw_=0,n=3): # vành nan bện
    for i in range(n):
        ph=i/n*6.283; pts=[]
        for b in np.linspace(0,2*np.pi,121): a_=b*tw_+ph; pts.append(bk(b,r+w*.7*math.cos(a_),h+w*.7*math.sin(a_)))
        tube(pts,w*.72,6,ROPE,col,CH,cap=False)
hoop(TH_,br(1)+.001,.0085,'#a07d4c',14); hoop(TH_-.030,br(.9)+.003,.0036,'#8f6735',18); hoop(.004,br(0)+.001,.0075,'#a27a44',11); hoop(.036,br(.14)+.003,.0036,'#8f6735',15)
for b in np.linspace(0,2*np.pi,10,endpoint=False)+.31: strap([bk(b,br(q)+.0025,q*TH_) for q in np.linspace(.0,1.,16)],.0052,.0016,np.array([math.cos(b),math.sin(b),0]),CH,'#94703c',False)
# thảo mộc, hoa trắng, quả đỏ, ống tre
top=BC+ax*(TH_*.90)
def leaf(p,d,L,w,col,up):
    L*=1.3; w*=1.45 # lá cong hai mặt, có gân giữa
    d=np.array(d,float); d/=np.linalg.norm(d); s=np.cross(d,up); s/=np.linalg.norm(s)+1e-9; u=np.cross(s,d); V=[];uv=[]; n_=9; bend=R.uniform(.15,.55)
    for i in range(n_):
        t=i/(n_-1); c=p+d*L*t-np.array([0,0,1.])*bend*L*t*t*.7; W=w*math.sin(math.pi*min(1,t**.75*.97+.02))**.9+.0006
        for a_ in (-1,-.5,0,.5,1): V.append(c+s*W*a_+u*(abs(a_)*W*.45+.0016*math.sin(t*17+a_*2)*abs(a_))); uv.append((a_*.5+.5,t))
    F=grid(n_,5); nn=len(V); add(np.concatenate([np.array(V),np.array(V)-u*.0006]),F+[tuple(i+nn for i in f_[::-1]) for f_ in F],PAPER,col,CH,uv+uv)
GR=['#4f7d2c','#3f6a28','#6a9636','#5c8a34','#477433']
def sprig(x,y,h,lean,nl,L): # cành nhiều lá
    b=top+e1*x+e2*y; tip=b+np.array([lean[0],lean[1],h]); pts=smoothp([b,b*.5+tip*.5+[lean[0]*-.1,0,.01],tip],10); tube(pts,[.0022]*9+[.0012],5,GOURD,'#5a6e30',CH)
    for i in range(nl): t=.28+.72*i/(nl-1); p=pts[int(t*9)]; a_=i*2.4+x*40; dd=np.array([math.cos(a_),math.sin(a_),.55+.5*t]); leaf(p,dd,L*R.uniform(.8,1.15),L*.20,R.choice(GR),np.array([0,0,1.]))
    leaf(tip,np.array([lean[0]*3,lean[1]*3,.10]),L*1.1,L*.20,R.choice(GR),np.array([0,1.,.1]))
for a in ((.070,.030,.115,(.060,.030),7,.074),(.045,-.030,.125,(.035,.0),7,.070),(.085,-.010,.075,(.075,.0),6,.066),(.020,.055,.100,(.018,.055),6,.066),(.060,.065,.060,(.050,.065),6,.060),(-.075,.045,.050,(-.050,.050),5,.052)): sprig(*a)
for i in range(6): # hoa trắng li ti
    b=top+e1*(-.012+.012*(i%3))+e2*(-.02+.020*(i//3)); tip=b+np.array([(i%3-1)*.020-.010,(i//3)*.016,.105+.014*((i*7)%4)]); tube(smoothp([b,b*.4+tip*.6+[.003,0,0],tip],8),.0013,5,GOURD,'#6d7e3c',CH)
    for j in range(8):
        a_=j*2.4; c=tip+np.array([math.cos(a_),math.sin(a_),0])*.0125*math.sqrt(j/8)+[0,0,.006*(1-j/8)]; tube([tip-[0,0,.014],c],.0006,4,GOURD,'#7d8c4a',CH); V=[c+[0,0,.0012]]
        for m_ in range(10): r_=.0062 if m_%2==0 else .0026; an=m_*.6283+j; V.append(c+np.array([math.cos(an)*r_,math.sin(an)*r_,.0022 if m_%2==0 else 0]))
        F=[(0,1+m_,1+(m_+1)%10) for m_ in range(10)]; nn=len(V); add(np.concatenate([np.array(V),np.array(V)-[0,0,.0008]]),F+[tuple(q+nn for q in f_[::-1]) for f_ in F],TAS,'#efe9da',CH); ball(c+[0,0,.0014],(.0016,)*3,(0,0,0),TAS,'#d6a93a',CH,0,5,7,0)
for i in range(16): a_=i*2.4; r_=.021*math.sqrt(i/16); ball(top+e1*(.028+math.cos(a_)*r_)+e2*(.082+math.sin(a_)*r_*.5)+ax*(.018+.010*((i*5)%3)/2),(.0064,)*3,(0,0,0),GOURD,'#a3281c',CH,0,8,10,0)
for x,y,rr_,h,lx in ((-.052,.012,.0215,.125,-.02),(-.030,-.040,.0165,.105,.03)): lat(top+e1*x+e2*y,[(rr_,-.05),(rr_,h*.45),(rr_*1.07,h*.47),(rr_*1.07,h*.51),(rr_,h*.53),(rr_,h-.002),(rr_*.97,h),(rr_*.78,h),(rr_*.76,h-.03),(.0005,h-.032)],GOURD,'#b8a266',CH,22,(lx,.1,1.))
# ---- quai gùi
both=[TB,SB]
for s in (1,-1):
    A=bk(math.radians(90+s*-58) if 0 else (math.radians(270-52) if s<0 else math.radians(270+52)),br(.93)+.004,TH_*.93); zq=[1.352,1.30,1.24,1.18]
    top_=[]
    for y_ in (.040,.018,-.006,-.032): r=TB.ray_cast(Vector((s*.076,y_,1.6)),Vector((0,0,-1)),1); top_.append(np.array(r[0])+[0,0,.004])
    fr_=[onf(s*x,z,.004) for x,z in ((.084,1.300),(.092,1.255),(.100,1.210),(.108,1.172))]; sd=[]
    for a_ in (35,60,85,112): d_=np.array([s*math.sin(math.radians(a_)),-math.cos(math.radians(a_)),0]); c_=np.array([0,-.035,1.150-.0006*(a_-35)]); r=TB.ray_cast(Vector(c_+d_*.135),Vector(-d_),.2); sd.append((np.array(r[0]) if r[0] else c_+d_*.10)+d_*.004)
    Bq=bk(math.radians(270+s*62),br(.42)+.004,TH_*.42); path=smoothp([A,A*.45+top_[0]*.55+[0,0,.012]]+top_+fr_+sd[1:]+[Bq],64)
    for _ in range(8): path[1:-1]=(path[:-2]+2*path[1:-1]+path[2:])/4
    nr=[]
    for i,p_ in enumerate(path):
        r=TB.find_nearest(Vector(p_)); nn=np.array(r[1]); d_=(p_-np.array(r[0]))@nn; nr.append(nn)
        if d_<.0040: path[i]=p_+nn*(.0040-d_)
    nr=np.array(nr)
    for _ in range(12): nr[1:-1]=(nr[:-2]+nr[1:-1]+nr[2:])/3
    nr/=np.linalg.norm(nr,axis=1)[:,None]; strap(path,.0098,.0026,nr,None,'#8a6a3e',False); L=np.linspace(0,1,64)
    for sd_ in (1,-1): t,n_,b_=frames(path,nr); rope(path+b_*sd_*.0088+n_*.0012,.0024,None,'#a07c48')
grp('props')
bpy.data.objects.remove(B)
for n,l in G.items():
    bpy.ops.object.select_all(action='DESELECT'); [o_.select_set(True) for o_ in l]; bpy.context.view_layer.objects.active=l[0]; bpy.ops.object.join(); o_=bpy.context.object; o_.name=n; print('PART',n,len(o_.data.vertices),sum(len(f_.vertices)-2 for f_ in o_.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('b.blend'))
