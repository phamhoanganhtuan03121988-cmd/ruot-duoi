# ===== khăn trùm + đuôi khăn + dây buộc bím (hp.py) =====
LEA,ROPE,MAT,GOURD,METAL=range(5); PUR,SKF,SLV,GOLD,SASH,BRN,WRP,SOLE,PAPER,FLAP,TAS=range(10,21); P=[]
exec(open('hp.py',encoding='utf8').read())
def setw(o,W):
    for j in np.nonzero(W.sum(0)>1e-6)[0]:
        g=o.vertex_groups.get(BN[j]) or o.vertex_groups.new(name=BN[j])
        for i in np.nonzero(W[:,j]>1e-4)[0]: g.add([int(i)],float(W[i,j]),'REPLACE')
def fixn(ob): bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free(); return ob
VH=np.array(V); hb=BVHTree.FromPolygons(VH.tolist(),[tuple(f) for f in F]); OL='#6f7a3e'
# trục khăn: mép trước nằm sát chân tóc, mép sau ở gáy
KN=np.array([.004,.108,1.486]); na,nb_=120,34; SV=[];uv=[]
edge=lambda a:np.interp(abs(a),[0,.35,.75,1.1,1.45,1.8,2.2,2.7,3.15],[1.582,1.580,1.572,1.560,1.546,1.530,1.508,1.482,1.470]) # a=0 trước
apex=np.array([0,.018,1.66])
for i in range(nb_+1):
    q=i/nb_
    for j in range(na):
        a=j/na*2*np.pi-np.pi; ze=edge(a); de=np.array([math.sin(a),-math.cos(a),(ze-C[2])/.105]); de/=np.linalg.norm(de); dt=apex-C; dt/=np.linalg.norm(dt); d=de*(1-q)+dt*q if 1 else 0; d/=np.linalg.norm(d)
        r0=hb.ray_cast(Vector(C+d*.4),Vector(-d),.4)[0]; r=np.linalg.norm(np.array(r0)-C) if r0 else .1; r1=1/np.linalg.norm(d/np.array([.1105,.1120,.1110])); r=max(r1,r+.0016) if q>.04 else max(r1*.985,r+.0012)
        dk=KN-C; dk/=np.linalg.norm(dk); u=np.cross(dk,[1,0,0]); u/=np.linalg.norm(u); v=np.cross(dk,u); an=math.atan2(d@u,d@v); near=math.acos(np.clip(d@dk,-1,1)); g=ss(2.6,.5,near) # nếp gấp toả từ nút
        fo=(.0030*math.sin(an*9+near*1.6)+.0016*math.sin(an*17+near*3+1))*g+.0011*math.sin(near*7+an*2)+.0012*ns(np.array([d*4]),1.7)[0]; fo+=.0022*math.exp(-(q/.035)**2)+.0014*math.sin(q*30+math.sin(a*2)*1.2)*ss(.30,.05,q)
        r+=fo*(1-ss(.45,.16,near)*.4); r=r*(1-ss(.40,.05,near)*.05); SV.append(C+d*r); uv.append((a*.11,q*.17))
SV=np.array(SV); G_=grid(nb_+1,na,False,True); rim=SV[:na]; inn=np.array([p+(C-p)/np.linalg.norm(C-p)*.0055 for p in rim]); inn2=np.array([p+(C-p)/np.linalg.norm(C-p)*.0065+[0,0,.022] for p in rim]); VV=np.concatenate([inn2,inn,SV]); 
o_=fixn(add(VV,grid(nb_+3,na,False,True),PUR,OL,'head',[(0,0)]*(2*na)+uv))
def knot(c,r,rot,seed):
    W_=[];u_=[]
    for i in range(17):
        for j in range(28): a_=i/16*np.pi; b=j/28*2*np.pi; d_=np.array([math.sin(a_)*math.cos(b),math.sin(a_)*math.sin(b),math.cos(a_)]); w=1+.10*math.sin(b*3+a_*4+seed)+.07*math.sin(a_*9+b*2); W_.append(d_*np.array(r)*w); u_.append((b*.02,a_*.02))
    from mathutils import Euler; fixn(add(np.array(W_)@np.array(Euler(rot).to_matrix()).T+c,grid(17,28,False,True),PUR,OL,'head',u_))
knot(KN+[0,.006,0],(.021,.015,.018),(.2,.3,0),0); knot(KN+[.012,.002,-.004],(.013,.013,.016),(.2,-.5,.4),2)
def tail(dirs,w0,w1,ph,nu=12,nv=30):
    p=smoothp([KN+np.array(d) for d in dirs],nv+1); W_=[];u_=[]; t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
    for i in range(nv+1):
        q=i/nv; s=np.cross(t[i],[0,0,1.]); s/=np.linalg.norm(s)+1e-9; u=np.cross(s,t[i]); s=s*math.cos(.9+q*.5)+u*math.sin(.9+q*.5); u=np.cross(s,t[i]); w=np.interp(q,[0,.15,.6,.9,1],[.008,.017,w0,w1,w1*.75])
        for j in range(nu+1): a_=j/nu*2-1; W_.append(p[i]+s*w*a_+u*(.0045*math.sin(a_*5+ph+q*4)*(1.2-q*.5)+.006*math.sin(q*6+ph)*q)+t[i]*(.018*(a_*.5)*q)); u_.append((a_*.03,q*.18))
    W_=np.array(W_); N0=len(W_); m=W_.reshape(nv+1,nu+1,3); G1=grid(nv+1,nu+1); Q=np.repeat(np.linspace(0,1,nv+1),nu+1)
    ob=add(np.concatenate([W_,W_+[0,0,.0016]]),G1+[tuple(k+N0 for k in f_[::-1]) for f_ in G1],PUR,OL,None,u_+u_)
    def ww(ob,q): W=np.zeros((len(q),len(BN))); k0=ss(0,.12,q); k1=ss(.3,.7,q); W[:,bi['head']]=1-k0; W[:,bi['k0']]=k0*(1-k1); W[:,bi['k1']]=k0*k1; setw(ob,W)
    ww(ob,np.concatenate([Q,Q])); ed=np.concatenate([m[2:,0],m[-1,1:],m[2:-1,-1][::-1]]); q_=np.concatenate([np.linspace(2/nv,1,nv-1),np.ones(nu),np.linspace(2/nv,1-1/nv,nv-2)[::-1]]); o2=tube(ed,.0015,5,PUR,'#616b34',None); ww(o2,np.repeat(q_,5))
tail([(0,.004,0),(.012,.040,-.008),(.026,.085,-.018),(.040,.135,-.040),(.050,.180,-.074)],.026,.020,.3); tail([(0,.004,-.004),(.004,.026,-.030),(.014,.050,-.068),(.026,.078,-.106),(.034,.100,-.142)],.024,.017,2.)
# dây vàng buộc bím
c,e=at_(.795); t=np.cross(e[0],e[1]); w=tw_(.795)
for i in range(5):
    cc=c+t*(i-2)*.0052; o_=tube([cc+(e[0]*math.cos(b)+e[1]*math.sin(b))*(.0135+.0008*(i%2)) for b in np.linspace(0,2*np.pi,25)],.0030,6,ROPE,'#c08a35',None,cap=False); setw(o_,np.tile(w,(len(o_.data.vertices),1)))
bpy.ops.object.select_all(action='DESELECT'); [o_.select_set(True) for o_ in P]; bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join(); SCF=bpy.context.object; SCF.name='scarf'; print('SCARF',len(SCF.data.vertices))
