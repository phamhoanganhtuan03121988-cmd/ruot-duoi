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
