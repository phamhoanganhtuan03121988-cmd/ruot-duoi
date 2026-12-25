import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from ref import *; import random
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('a0.blend')); D=bpy.data.objects; HS=bpy.context.scene['HS']; pv=PV; R=random.Random(5)
LEA,ROPE,MAT,GOURD,METAL,SCARF,LEAF,CLOTH=range(8); P=[]
def add(V,F,kind,col,bone=None,uv=None): # V Nx3
    V=np.asarray(V,float); me=bpy.data.meshes.new('p'); me.from_pydata(V.tolist(),[],[list(map(int,f)) for f in F]); me.update(); o=bpy.data.objects.new('p',me); bpy.context.scene.collection.objects.link(o); n=len(V)
    c=me.color_attributes.new('col','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.concatenate([np.tile(srgb(col),(n,1)),np.ones((n,1))],1).astype(np.float32).ravel())
    k=np.zeros((n,4),np.float32); k[:,0]=kind; k[:,3]=1; 
    if uv is not None: k[:,1:3]=uv
    a=me.color_attributes.new('kd','FLOAT_COLOR','POINT'); a.data.foreach_set('color',k.ravel())
    if bone: o.vertex_groups.new(name=bone).add(list(range(n)),1,'REPLACE')
    if kind in (LEA,ROPE,GOURD,METAL): bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    smooth(o); P.append(o); return o
def grid(nu,nv,closeu=False,closev=False):
    F=[]; 
    for i in range(nu if closeu else nu-1):
        for j in range(nv if closev else nv-1): F.append((i*nv+j,((i+1)%nu)*nv+j,((i+1)%nu)*nv+(j+1)%nv,i*nv+(j+1)%nv))
    return F
def frames(p,up=None):
    p=np.asarray(p,float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; n=np.zeros_like(p); a=np.array(up if up is not None else (0,0,1.) if abs(t[0][2])<.9 else (1.,0,0))
    for i in range(len(p)):
        if up is None and i: a=n[i-1]
        v=(up[i] if up is not None and np.ndim(up)==2 else a)-t[i]*np.dot(up[i] if up is not None and np.ndim(up)==2 else a,t[i]); n[i]=v/(np.linalg.norm(v)+1e-9)
    return t,n,np.cross(t,n)
def smoothp(p,n):
    from mathutils import geometry
    p=np.asarray(p,float); q=np.concatenate([2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]]); o=[]
    for s in np.linspace(0,len(p)-1-1e-6,n):
        i=int(s); t=s-i; a,b,c,d=q[i:i+4]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
def tube(p,r,k=8,kind=ROPE,col='#a88752',bone=None,flat=1,up=None,cap=True,closed=False,pw=1):
    p=np.asarray(p,float); t,n,b=frames(p,up); r=np.broadcast_to(np.asarray(r,float),(len(p),)); a=np.arange(k)/k*2*np.pi; c=np.cos(a); s=np.sin(a); c=np.sign(c)*abs(c)**pw; s=np.sign(s)*abs(s)**pw
    V=(p[:,None]+r[:,None,None]*(b[:,None]*c[None,:,None]+n[:,None]*s[None,:,None]*flat)).reshape(-1,3); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); uv=np.stack([np.repeat(L,k),np.tile(a/6.283,len(p))],1); F=grid(len(p),k,closed,True)
    if cap and not closed: F+= [tuple(range(k)),tuple(reversed(range((len(p)-1)*k,len(p)*k)))]
    return add(V,F,kind,col,bone,uv)
def rope(p,r,bone,col='#b08f58'): # dây bện 3 tao
    p=np.asarray(p,float); t,n,b=frames(p); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))])
    for k in range(3): a=L/(r*4.2)*6.283/2+k*2.094; tube(p+(n*np.cos(a)[:,None]+b*np.sin(a)[:,None])*r*.55,r*.62,5,ROPE,col,bone)
def rbox(c,h,rd,kind,col,bone,rot=(0,0,0),n=8,mod=None): # hộp bo tròn, phồng
    V=[];F=[]; h=np.array(h,float); g=np.linspace(-1,1,n+1)
    for ax in range(3):
        for s in (-1,1):
            b=len(V); 
            for i in range(n+1):
                for j in range(n+1): q=[0,0,0]; q[ax]=s; q[(ax+1)%3]=g[i]; q[(ax+2)%3]=g[j]; V.append(q)
            for i in range(n):
                for j in range(n): f=(b+i*(n+1)+j,b+(i+1)*(n+1)+j,b+(i+1)*(n+1)+j+1,b+i*(n+1)+j+1); F.append(f if s>0 else f[::-1])
    V=np.array(V,float)*h; I=np.clip(V,-(h-rd),h-rd); d=V-I; l=np.linalg.norm(d,axis=1)[:,None]; V=I+d/np.maximum(l,1e-9)*rd*(l>1e-9)
    if mod: V=mod(V)
    from mathutils import Euler; M=np.array(Euler(rot).to_matrix()); V=V@M.T+np.array(c); o=add(V,F,kind,col,bone); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(o.data); bm.free(); smooth(o); return o
def strap(p,w,th,nr,bone,col='#5a3a24',stitch=True): # dải da: nr = pháp tuyến ngoài
    p=np.asarray(p,float); nr=np.broadcast_to(np.asarray(nr,float),p.shape); t,n,b=frames(p,nr); prof=[(-1,-.6),(-1,.5),(-.86,1),(.86,1),(1,.5),(1,-.6)]; V=np.stack([p+b*x*w+n*y*th for x,y in prof],1).reshape(-1,3); k=len(prof); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); F=grid(len(p),k,False,True)+[tuple(range(k)),tuple(reversed(range((len(p)-1)*k,len(p)*k)))]; o=add(V,F,LEA,col,bone,np.stack([np.repeat(L,k),np.tile([x for x,_ in prof],len(p))],1))
    if stitch: st(p+b*w*.74+n*th,n,bone); st(p-b*w*.74+n*th,n,bone)
    return o
def st(p,n,bone,step=.0115): # đường chỉ may nổi
    p=np.asarray(p,float); n=np.broadcast_to(n,p.shape); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); V=[];F=[]
    for s in np.arange(step/2,L[-1]-step*.3,step):
        q=np.array([np.interp(s+d*step*.31,L,p[:,i]) for d in (-1,1) for i in range(3)]).reshape(2,3); m=np.array([np.interp(s,L,n[:,i]) for i in range(3)]); u=q[1]-q[0]; b=np.cross(u,m); b/=np.linalg.norm(b)+1e-9; k=len(V); m0=q.mean(0); e=.00115; V+= [q[0]-m*.0005,m0+b*e,q[1]-m*.0005,m0-b*e,m0+m*.0012]; F+=[(k,k+1,k+4),(k+1,k+2,k+4),(k+2,k+3,k+4),(k+3,k,k+4)]
    if V: add(V,F,ROPE,'#c9a46a',bone)
def buckle(c,n,u,s,bone): # khoá vuông + chốt
    c=np.array(c,float); n=np.array(n,float); n/=np.linalg.norm(n); u=np.array(u,float); u-=n*u.dot(n); u/=np.linalg.norm(u); v=np.cross(n,u); w=s; h=s*.82; r=.25*s; pts=[]
    for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for a in (0,45,90): an=math.radians(a0+a); pts.append(c+u*(sx*(w-r)+r*math.cos(an))+v*(sy*(h-r)+r*math.sin(an)))
    tube(pts+[pts[0]],.0030*s/.02,6,METAL,'#a88a54',bone); tube([c-u*w,c+n*.003,c+u*w],.0022*s/.02,5,METAL,'#a88a54',bone)
nz=lambda V,f,o=0: fbm(V,f,3,o)
# ===== ba lô da (toạ độ đo từ ảnh sau) =====
K='pack'; X=lambda u:(CB-u)/SC; Z=lambda v:(G0-v)/SC
def puff(V):
    x,y,z=V[:,0]/.170,V[:,1]/.085,V[:,2]/.200; V=V.copy(); V[:,1]*=1+.14*(1-x*x)*(1-z*z)*(y>0); V[:,0]*=1-.05*np.clip(z,0,1)**2; n=nz(V,12)*.0040; d=V/np.linalg.norm(V,axis=1)[:,None]; return V+d*n[:,None]
rbox((X(508),.205,Z(536)),(.170,.085,.204),.040,LEA,'#4e3024',K,n=22,mod=puff)
for s in (-1,1): # túi hông + nắp
    c=s*.186; rbox((c,.200,Z(625)),(.034,.062,.088),.026,LEA,'#4a2d22',K,n=12,mod=lambda V: V*(1+.05*nz(V+s,26)[:,None])); rbox((c+s*.006,.200,Z(566)),(.036,.066,.026),.018,LEA,'#5a382a',K,n=8,rot=(0,s*.18,0))
rbox((X(485),.303,Z(620)),(.092,.020,.073),.018,LEA,'#50321f',K,n=14,mod=lambda V: V*(1+.03*nz(V,24)[:,None]))
def flap(xc,ztop,zbot,w,y0,yb,col,n=24,edge=.0055,rc=.030,roof=.05):
    U=np.linspace(-1,1,n); T=np.linspace(0,1,n); V=[]
    for t in T:
        for u in U:
            if t<.35: a=t/.35*math.pi/2; y=y0+(yb-y0)*math.sin(a); z=ztop-(1-math.cos(a))*roof
            else: q=(t-.35)/.65; y=yb+.010*math.sin(q*3.14)-.002*q; h=ztop-roof-zbot; ex=max(0,abs(u)*w-(w-rc)); z=ztop-roof-q*(h-(rc-math.sqrt(max(0,rc*rc-ex*ex))))
            V.append((xc+u*w,y,z))
    V=np.array(V); V[:,1]+=nz(V,18,9)*.003; m=V.reshape(n,n,3); dt=np.gradient(m,axis=0); du=np.gradient(m,axis=1); N=np.cross(du,dt); N/=np.linalg.norm(N,axis=2)[...,None]; N*=np.sign(N[n//2,n//2,1]+1e-9); B=(m-N*edge).reshape(-1,3); k=n*n; F=[f[::-1] for f in grid(n,n)]+[tuple(k+i for i in f) for f in grid(n,n)]; rim=[i for i in range(n)]+[i*n+n-1 for i in range(1,n)]+[(n-1)*n+i for i in range(n-2,-1,-1)]+[i*n for i in range(n-2,0,-1)]
    F+=[(rim[i],rim[(i+1)%len(rim)],k+rim[(i+1)%len(rim)],k+rim[i]) for i in range(len(rim))]; add(np.concatenate([m.reshape(-1,3),B]),F,LEA,col,K)
flap(X(499),Z(366),Z(486),.133,.115,.302,'#5a382a'); flap(X(499),Z(540),Z(595),.074,.290,.331,'#5a382a',n=16,rc=.018,roof=.008)
for u in (430,570): # quai cài nắp + khoá
    x=X(u); p=smoothp([(x,.308,Z(433)),(x,.316,Z(460)),(x,.317,Z(485)),(x,.312,Z(500)),(x,.316,Z(525)),(x,.330,Z(560)),(x,.334,Z(594))],22); strap(p,.0172,.0032,(0,1,0),K,'#55352a',False); buckle((x,.3215,Z(507)),(0,1,0),(1,0,0),.0215,K)
# ===== chiếu cói cuộn =====
MC=np.array([X(508),.238,Z(323)]); MR=.0605; a=np.linspace(0,2*np.pi*4.4,110); r=.012+(MR-.012)*a/a[-1]
sec=np.stack([np.cos(a)*r,np.sin(a)*r],1); XX=np.linspace(-1,1,9)*.225; V=[];uv=[]
for x in XX:
    for j,(y,z) in enumerate(sec): w=.003*math.sin(j*.21+1)*(1 if x>0 else -1); V.append((MC[0]+x+(w if abs(x)>.22 else 0),MC[1]+y,MC[2]+z)); uv.append((x,a[j]/a[-1]*4.4*.2))
o=add(V,grid(9,110),MAT,'#a8905a',K,uv); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.0066; m.offset=0; only(o); bpy.ops.object.modifier_apply(modifier='s'); smooth(o)
for u in (434,582):
    q=np.linspace(-.9,2*np.pi-.9,28); x=X(u); rr=MR+.0065; p=np.stack([q*0+x,MC[1]+np.cos(q)*rr,MC[2]+np.sin(q)*rr],1); strap(p,.0185,.0030,p-np.array([x,MC[1],MC[2]]),K,'#55352a',False); buckle((x,MC[1]+rr+.004,Z(321)),(0,1,0),(1,0,0),.0195,K)
    p=smoothp([(x,MC[1]+rr*.80,MC[2]-rr*.62),(x,.300,Z(362)),(x,.306,Z(381))],8); strap(p,.0172,.0030,(0,1,0),K,'#55352a',False)
# ===== quai đeo =====
sh=bpy.data.libraries.load(os.path.abspath('shirt.blend')); 
with sh as (A_,B_): B_.objects=['shirt']
SH=B_.objects[0]; bpy.context.scene.collection.objects.link(SH); bv=BVHTree.FromObject(SH,bpy.context.evaluated_depsgraph_get())
def onsh(p,off): # chiếu lên áo
    o=[];n=[]
    for q in p:
        c=Vector((q[0]*.55,.0,min(q[2],1.30))); d=(Vector(q)-c).normalized(); h=bv.ray_cast(c+d*.6,-d,.6); 
        if h[0] is None: o.append(Vector(q)); n.append(d)
        else: o.append(h[0]+d*off); n.append((h[1] if h[1].dot(d)>0 else -h[1])*.4+d)
    o=np.array(o); n=np.array(n)
    for _ in range(6): o[1:-1]=(o[:-2]+2*o[1:-1]+o[2:])/4; n[1:-1]=(n[:-2]+2*n[1:-1]+n[2:])/4
    for i,q in enumerate(o):
        c=Vector((q[0]*.55,.0,min(q[2],1.30))); d=(Vector(q)-c).normalized(); h=bv.ray_cast(c+d*.6,-d,.6)
        if h[0] is not None and (h[0]-c).length+off*.75>(Vector(q)-c).length: o[i]=h[0]+d*off*.85
    return o,n
for s in (-1,1):
    p=smoothp([(s*.100,.125,1.345),(s*.112,.080,1.43),(s*.122,.010,1.45),(s*.130,-.08,1.39),(s*.134,-.14,1.30),(s*.146,-.13,1.17),(s*.162,-.09,1.07),(s*.172,.00,1.03),(s*.160,.10,1.01)],64); q,n=onsh(p,.006); strap(q,.0205,.0038,n,None,'#50322a',False)
    for zt in ((1.297,1.144) if s<0 else (1.297,)):
      fr=np.nonzero(n[:,1]<0)[0]; i=int(fr[np.argmin(abs(q[fr,2]-zt))]); tt=q[i+1]-q[i-1]; buckle(q[i]+n[i]/np.linalg.norm(n[i])*.0065,n[i],np.cross(n[i],tt),.025,None)
# thắt lưng
q=np.linspace(0,2*np.pi,73)[:-1]; p=np.stack([np.sin(q)*.2,-np.cos(q)*.2,q*0+1.0205],1); o=[]
for v in p:
    c=Vector((0,-.01,1.0205)); d=Vector((v[0],v[1],0)).normalized(); h=[bv.ray_cast(c+Vector((0,0,z))+d*.5,-d,.5)[0] for z in (-.010,0,.010)]; h=[(x-c-Vector((0,0,x.z-c.z))).length for x in h if x]; o.append(np.array(c+d*(max(h) if h else .14)))
o=np.array(o); rr=np.linalg.norm(o-np.array([0,-.01,1.0205]),axis=1)
for _ in range(8): rr=np.maximum(rr*.0,(np.roll(rr,1)+2*rr+np.roll(rr,-1))/4)
o=np.array([0,-.01,1.0205])+np.stack([np.sin(q),-np.cos(q),q*0],1)*(rr+.0045)[:,None]; strap(np.concatenate([o,o[:1]]),.0185,.0036,np.concatenate([o,o[:1]])-np.array([0,-.01,1.0205]),'hips','#4a2d1b'); buckle(o[0]+[.006,-.0065,0],(0,-1,0),(1,0,0),.027,'hips'); kx=-.074; ky=o[np.argmin(np.hypot(o[:,0]-kx,(o[:,1]+.1)*.2)),1]; rbox((kx,ky-.010,1.021),(.017,.009,.023),.008,LEA,'#4c2f26','hips',rot=(0,.35,0),n=8); strap(smoothp([(kx,ky-.014,1.012),(kx-.006,ky-.026,.965),(kx-.012,ky-.036,.90),(kx-.016,ky-.040,.84),(kx-.018,ky-.036,.797)],18),.0172,.0030,(0,-1,.1),'belt','#50322a',False)

# ===== bầu nước, thừng =====
def lathe(c,prof,bone,col,kind=GOURD,n=22,sq=1):
    pr=smoothp([(r,z,0) for r,z in prof],22); V=[(c[0]+math.cos(t/n*6.283)*max(r,0)*sq,c[1]+math.sin(t/n*6.283)*max(r,0),c[2]+z) for r,z,_ in pr for t in range(n)]; add(V,[f[::-1] for f in grid(len(pr),n,False,True)],kind,col,bone)
def gourd(gx,gy,zb,bn,kt,sy): # zb: tâm bầu lớn; kt: điểm nút thắt
    lathe((gx,gy,zb),[(.001,-.058),(.034,-.050),(.055,-.018),(.057,.006),(.043,.038),(.021,.052),(.020,.060),(.031,.076),(.033,.092),(.023,.112),(.0115,.121),(.011,.134)],bn,'#c07a38'); lathe((gx,gy,zb+.132),[(.0125,0),(.0125,.012),(.001,.013)],bn,'#7a5230',ROPE,12)
    a=np.linspace(0,6.283,40); rope(np.stack([gx+np.cos(a)*.0235,gy+np.sin(a)*.0235,a*0+zb+.058],1),.0042,bn); rope(np.stack([gx+np.cos(a)*.0585,gy+a*0,zb+np.sin(a)*.0585],1),.0036,bn)
    k=np.array(kt)
    for s in (-1,1): rope(smoothp([(gx+s*.024,gy,zb+.058),(gx+s*.026,gy+sy*.004,zb+.10),(gx+s*.016,gy+sy*.004,(zb+.13+k[2])/2),tuple(k)],24),.0046,bn)
    for q in range(3): t=np.linspace(0,6.283,20); rope(np.stack([k[0]+np.cos(t)*.013,k[1]+np.sin(t)*.012*(1 if q else .7),k[2]+q*.010-.004+np.sin(t+q*2)*.006],1),.0056,bn)
gourd(X(642),.318,Z(615),K,(X(630),.305,Z(436)),1)
rx=X(575); t=np.linspace(0,1,50); an=t*6.283; rope(np.stack([rx+np.sin(an)*.020*(1-.15*np.cos(an)),.338+np.cos(an*2)*.004,Z(650)+np.cos(an)*.050],1),.0088,K)
for k in range(3): u=np.linspace(0,6.283,18); rope(np.stack([rx+np.cos(u)*.014,.338+np.sin(u)*.013,Z(604)+k*.010+np.sin(u+k)*.005],1),.0062,K)
gourd(.158,-.178,Z(605),'chest',(.143,-.150,Z(438)),-1)
# ===== khăn rằn quanh cổ =====
for i,(RR,z0,r0,ph) in enumerate(((.078,1.450,.033,0),(.086,1.418,.032,2.0),(.066,1.474,.025,4.0))):
    n=72; k=24; q=np.linspace(0,2*np.pi,n,endpoint=False); V=[];uv=[]
    for a in q:
        c=np.array([math.sin(a)*RR*1.02,-.006-math.cos(a)*RR*(1.12 if math.cos(a)>0 else .92),z0-math.cos(a)*-(-.016)-.010*math.sin(a*2+ph)*.5-(.012 if i==1 else 0)*max(0,math.cos(a))]); e=np.array([math.sin(a),-math.cos(a),0]); r=r0*(1+.13*math.sin(a*3+ph)+.08*math.sin(a*7+ph*2))
        for j in range(k): b=j/k*6.283; fo=1+.15*math.sin(b*5+a*2.0+ph+1.3*math.sin(a*2+ph))+.07*math.sin(b*9-a*4+ph); V.append(c+(e*math.cos(b)*.86+np.array([0,0,1])*math.sin(b)*.92)*r*fo); uv.append((a*RR*1.0,j/k*.24+a*RR*.10))
    V=np.array(V); F=[f[::-1] for f in grid(n,k,True,True)]
    # u khép vòng: nhân đôi hàng cuối
    V[:,2]-=.030*ss(.03,-.06,V[:,1])*ss(1.36,1.42,V[:,2]); V=np.concatenate([V,V[:k]]); uv=np.array(uv+[(6.28318*RR,j/k*.24+6.28318*RR*.10) for j in range(k)]); add(V,grid(n+1,k,False,True),SCARF,'#b0282a',None if i<2 else 'neck',uv)
# ===== dép quai da =====
FB=D['full']; fc=co(FB); fb=BVHTree.FromObject(FB,bpy.context.evaluated_depsgraph_get()); from mathutils import geometry as GE
for s,K2 in ((1,'aL'),(-1,'aR')):
    q=fc[(fc[:,2]<.062)&(fc[:,0]*s>0)][:,:2]; hu=q[GE.convex_hull_2d([Vector(v) for v in q])]; cen=hu.mean(0); an=np.linspace(0,6.28318,49)[:-1]; ol=[]
    for t in an: # bao lồi -> đường viền đều, nới 5mm
        d=np.array([math.sin(t),math.cos(t)]); ed_=np.roll(hu,-1,0)-hu; w=hu-cen; den=d[0]*ed_[:,1]-d[1]*ed_[:,0]; den=np.where(abs(den)<1e-9,1e-9,den); tt=(w[:,0]*ed_[:,1]-w[:,1]*ed_[:,0])/den; uu=(w[:,0]*d[1]-w[:,1]*d[0])/den; ok=(tt>0)&(uu>=-1e-6)&(uu<=1+1e-6); ol.append(cen+d*(tt[ok].min()+.0075))
    ol=np.array(ol); 
    for _ in range(2): ol=(np.roll(ol,1,0)+2*ol+np.roll(ol,-1,0))/4
    V=[];lv=((.90,.036),(.985,.0365),(1,.034),(1,.024),(1.02,.0225),(1.02,.004),(.985,.0))
    for k,z in lv: V+=[(*(cen+(o-cen)*k),z) for o in ol]
    n=48; F=grid(len(lv),n,False,True)+[tuple(range(n)),tuple(range((len(lv)-1)*n,len(lv)*n))]; add(V,F,LEA,'#8a6a48',K2)
    ax2=np.array([s*.52,-.85]); ax2/=np.linalg.norm(ax2) # trục bàn chân
    def hoop(c,nm,w,lo=.026,col='#5b3a25',full=False):
        c=np.array(c,float); nm=np.array(nm,float); nm/=np.linalg.norm(nm); side=np.cross(nm,[0,0,1.]); side/=np.linalg.norm(side); up=np.cross(side,nm); up*=np.sign(up[2]); P2=[];N2=[]
        for t in np.linspace(0 if not full else 0,np.pi if not full else 2*np.pi,30 if not full else 44):
            d=side*math.cos(t)+up*math.sin(t); hs=[fb.ray_cast(Vector(c+nm*e+d*.16),Vector(-d),.16)[0] for e in (-w*.8,0,w*.8)]; r=[(np.array(x)-c)@d for x in hs if x]; r=max(r) if r else .03; P2.append(r); N2.append(d)
        P2=np.array(P2); 
        for _ in range(3): Q=P2.copy(); Q[1:-1]=(P2[:-2]+2*P2[1:-1]+P2[2:])/4; P2=np.maximum(P2,Q)
        N2=np.array(N2); p=c+N2*(P2+.0025)[:,None]
        if not full: p=np.concatenate([[p[0]*[1,1,0]+[0,0,lo]],p,[p[-1]*[1,1,0]+[0,0,lo]]]); N2=np.concatenate([N2[:1],N2,N2[-1:]])
        strap(p,w,.0024,N2,K2,col); return p,N2
    q=fc[(fc[:,0]*s>0)&(fc[:,2]<.13)]; al=lambda y,z:[float(np.mean([v[0] for v in q if abs(v[1]-y)<.008 and v[2]<z+.03])),y,z]
    f3=[ax2[0],ax2[1],0]; hoop(al(-.116,.046),f3,.0165); p,N2=hoop(al(-.050,.050),[ax2[0],ax2[1],.55],.0125)
    p,N2=hoop([s*.1715,.016,.128],[0,-.20,1],.0125,full=True); i=int(np.argmax(p[:,0]*s-p[:,1]*.4)); buckle(p[i]+N2[i]*.005,N2[i],(0,0,1),.0135,K2)
    for dy,z1 in ((.014,.112),):
        for sd in (-1,1):
            c0=s*.1715; pp=[]; 
            for z in np.linspace(.030,z1,9): h=fb.ray_cast(Vector((c0+sd*.12,dy-(z-.03)*.10,z)),Vector((-sd,0,0)),.12)[0]; pp.append([(h.x if h else c0+sd*.035)+sd*.0022,dy-(z-.03)*.10,z])
            pp=np.array(pp); 
            for _ in range(3): pp[1:-1,0]=np.where(sd>0,np.maximum(pp[1:-1,0],(pp[:-2,0]+pp[2:,0])/2),np.minimum(pp[1:-1,0],(pp[:-2,0]+pp[2:,0])/2))
            strap(pp,.0085,.0024,(sd,0,0),K2,'#5b3a25',False)
# ===== nón lá =====
Rn=.186; Hn=.181; tilt=-.345; hc=np.array([0,-.004,1.612]); V=[];uv=[];n=84; m=13
def cone(q,a,ins=0): z=Hn*(1-q)-math.sin(q*3.14)*.009; return (math.cos(a)*q*Rn*(1+.004*math.sin(a*5+1)),math.sin(a)*q*Rn,z-ins+.0016*abs(math.sin(a*27))*q+.003*math.sin(a*3)*q)
ct,snn=math.cos(tilt),math.sin(tilt); tf=lambda v:(hc[0]+v[0],hc[1]+v[1]*ct-v[2]*snn,hc[2]+v[1]*snn+v[2]*ct)
for ins,fl in ((0,0),(.0035,1)):
    V=[tf(cone(max(.004,i/(m-1)),j/n*6.28318,ins)) for i in range(m) for j in range(n+1)]; uv=[(i/(m-1),j/n+2*ins/.0035) for i in range(m) for j in range(n+1)]; F=grid(m,n+1); add(V,F if fl else [f[::-1] for f in F],LEAF,'#d8b878','head',uv)
a=np.linspace(0,6.28318,110); tube([tf(cone(1,x,.0015)) for x in a],.0034,8,ROPE,'#d3a56a','head',cap=False)
for i in range(26): x=(i+.5)/26*6.28318; tube([tf(cone(q_,x+d_,-.0012)) for q_,d_ in ((.955,0),(.985,0))]+[tf(cone(1.022,x,.001)),tf(cone(1.0,x,.0058)),tf(cone(.965,x,.0050))],.0016,5,ROPE,'#b98850','head')
for i in range(1,13): q=i/13; tube([tf(cone(q,x,.0048)) for x in np.linspace(0,6.28318,64)],.0016,5,MAT,'#a97f44','head',cap=False)
for i in range(16): x=i/16*6.283; tube([tf(cone(q,x,.0056)) for q in np.linspace(.03,1,9)],.0019,5,MAT,'#a97f44','head')
lathe(tf((0,0,Hn-.006)),[(.013,-.004),(.011,.003),(.004,.008),(.0005,.009)],'head','#a4763a',ROPE,12)
E1=lambda x,y,z:tuple(pv+(np.array([x,y,z])-pv)*HS)
import json; json.dump([list(map(float,tf(cone(.74,math.pi*(1 if s<0 else 0)-s*.25,.004)))) for s in (-1,1)],open('quai.json','w')); json.dump({'Rn':Rn,'Hn':Hn,'tilt':tilt,'hc':list(map(float,hc))},open('non.json','w'))
bpy.data.objects.remove(SH)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in P]; bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join(); pr=bpy.context.object; pr.name='props'; print('PROPS',len(pr.data.vertices),sum(len(f.vertices)-2 for f in pr.data.polygons)); 
for o in list(D):
    if o is not pr: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('props.blend'))
