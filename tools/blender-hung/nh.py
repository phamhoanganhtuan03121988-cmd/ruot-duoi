# Đầu Lan: người mẫu nữ tả thực, uốn một lần bằng trường biến dạng mượt (r^3), không kéo từng điểm.
# Toạ độ làm việc: mm, gốc = giữa hai mắt, x phải khung hình (+ = trái nhân vật), y trước = âm, z lên.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from srcm import *
fresh(); D=bpy.data.objects; H,h,E,R0=male_src(1); H.name='head'; h=h*1000; E=[np.array(e)*1000 for e in E]; R0*=1000
h=(h+h[KDm][:,:]*[-1,1,1])/2 if 0 else h
PL=[tuple(p.vertices) for p in H.data.polygons]; n=len(h); eh=np.empty(len(H.data.edges)*2,np.int64); H.data.edges.foreach_get('vertices',eh); eh=eh.reshape(-1,2); dh=np.bincount(eh.ravel(),minlength=n)
def avg(P): S=np.zeros_like(P); np.add.at(S,eh[:,0],P[eh[:,1]]); np.add.at(S,eh[:,1],P[eh[:,0]]); return S/(dh[:,None] if P.ndim>1 else dh)
def smf(P,k,w=None): # làm mượt một trường trên mặt lưới
    for _ in range(k): d=(avg(P)-P)*.6; P=P+(d if w is None else d*(w[:,None] if P.ndim>1 else w))
    return P
bv0=BVHTree.FromPolygons(h.tolist(),PL)
def hit(o,d): r=bv0.ray_cast(Vector(o),Vector(d),900)[0]; return np.array(r)
F=lambda x,z:hit((x,-400,z),(0,1,0)); U=lambda x,y:hit((x,y,-175 if y<30 else -128),(0,0,1)); Sd=lambda y,z:hit((300,y,z),(-1,0,0)); Bk=lambda x,z:hit((x,400,z),(0,-1,0)); Tp=lambda y:hit((0,y,300),(0,0,-1))
KX,KZ,KR,SH,RECE=1.30,1.12,1.18,.20,-1.0
def bih(P0,D,fix,free): # giải song điều hoà trên lưới (gradient liên hợp): D cho trước ở ngoài free, tự nối mượt ở free
    w=1/np.maximum(np.linalg.norm(P0[eh[:,0]]-P0[eh[:,1]],axis=1),.3); g=np.bincount(eh[:,0],w,n)+np.bincount(eh[:,1],w,n); a_,b_=eh[:,0],eh[:,1]
    Lp=lambda X:X-np.stack([(np.bincount(a_,w*X[b_,k],n)+np.bincount(b_,w*X[a_,k],n))/g for k in range(X.shape[1])],1)
    LT=lambda X:X-np.stack([(np.bincount(a_,w*X[b_,k]/g[b_],n)+np.bincount(b_,w*X[a_,k]/g[a_],n)) for k in range(X.shape[1])],1)
    f=free[:,None]; X=D*(~f); r=-LT(Lp(X))*f; p=r.copy(); rs=(r*r).sum(0); r0=rs.copy(); Y=np.zeros_like(X)
    for it in range(1500):
        Ap=LT(Lp(p))*f; al=rs/np.maximum((p*Ap).sum(0),1e-30); Y+=p*al; r-=Ap*al; rn=(r*r).sum(0)
        if (rn<r0*1e-9+1e-18).all(): break
        p=r+p*(rn/np.maximum(rs,1e-30)); rs=rn
    print('MIDcg',it); return X+Y
# ---- 2) uốn cả khối theo ảnh
LM=[]
def L(p,x=None,y=None,z=None,dy=None,mir=True):
    p=np.array(p,float); t=np.array([p[0] if x is None else x,(p[1]+(dy or 0)) if y is None else y,p[2] if z is None else z],float); LM.append((p,t))
    if mir and abs(p[0])>.5: LM.append((p*[-1,1,1],t*[-1,1,1]))
exec(open('moc.py',encoding='utf8').read())
S=np.array([a for a,_ in LM]); T=np.array([b for _,b in LM]); C=np.array([[np.sign(c[0])*30.9,c[1]-R0+RECE+R0*KR,0] for c in E]); 
for c,c1 in zip(E,C): S=np.concatenate([S,[c]]); T=np.concatenate([T,[[c1[0],c[1]+RECE,0]]])
def tps(S,T,lam=30.):
    f=lambda a,b:np.sqrt(((a[:,None]-b[None])**2).sum(2))**3/1e3; m=len(S); K=f(S,S)+np.eye(m)*lam; Q=np.concatenate([np.ones((m,1)),S/100],1); A=np.zeros((m+4,m+4)); A[:m,:m]=K; A[:m,m:]=Q; A[m:,:m]=Q.T; X=np.linalg.solve(A,np.concatenate([T-S,np.zeros((4,3))])); return lambda P:P+f(P,S)@X[:m]+np.concatenate([np.ones((len(P),1)),P/100],1)@X[m:]
W=tps(S,T,LAM); h2=W(h); e_=np.linalg.norm(W(S)-T,axis=1); print('MIDfit',e_.max().round(1),e_.mean().round(2))
R=R0*KR; DD=np.zeros_like(h2); fix=np.zeros(n,bool); far=np.ones(n,bool)
for c,c1 in zip(E,C):
    sg=np.sign(c[0]); d_=h-c; L0=np.linalg.norm(d_,axis=1); q=d_*np.array([KX,KR,KZ]); q[:,2]+=SH*d_[:,0]*sg*KX; q=q/np.maximum(np.linalg.norm(q,axis=1),1e-6)[:,None]*(L0*KR)[:,None]; nr=L0<R0*NEAR; DD[nr]=(c1+q-h2)[nr]; fix|=nr; rr=np.linalg.norm((h2-c1)*np.array([1,.8,1]),axis=1); far&=~(rr<FARR)
free=~fix&~far; print('MIDfree',free.sum(),fix.sum()); h=h2+bih(h2,DD,fix,free)
exec(open('sua.py',encoding='utf8').read())
# cười mỉm lúc thản nhiên: nhấc hai khoé môi bằng một trường mượt, má theo nhẹ
SM=np.array([1.6,.7,2.2]); hs_=h.copy()
for sg in (-1,1):
    i_=int(np.argmin(((h-np.array([sg*23.8,-16,-58.5]))**2).sum(1))); q_=h[i_]; k_=np.exp(-((hs_-q_)**2).sum(1)/(2*8.0**2)); h=h+k_[:,None]*SM*[sg,1,1]
    k_=np.exp(-((hs_[:,0]-sg*36)/12.)**2-((hs_[:,2]+34)/12.)**2)*(hs_[:,1]<30); h=h+k_[:,None]*np.array([sg*.3,-1.1,.8]); print('MIDcuoi',q_.round(1))
T0_=np.array([0,-.072,1.622]); toB=lambda p:p*1.08/1000+T0_
if not os.environ.get('CLAY'): exec(open('bc.py',encoding='utf8').read())
import time
if os.environ.get('CLAY'):
    setco(H,h/1000); smooth(H); H.data.materials.append(mat('sk',(.55,.5,.47),.45)); em=mat('e',(.8,.8,.8),.2)
    for c in C: bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=R/1000,location=c/1000); o=bpy.context.object; smooth(o); o.data.materials.append(em)
    gpu(); stage(1.7); bpy.data.worlds['w'].node_tree.nodes['Background'].inputs[1].default_value=.4; shot('n9.png',(0,-2,0),(0,0,0),50,(16,16),1); c=bpy.data.cameras['c']; c.type='ORTHO'; c.ortho_scale=.25
    shot('n0.png',(0,-2,-.02),(0,0,-.02),50,(800,800),20); shot('n1.png',(-2,.06,-.02),(0,.06,-.02),50,(800,800),20); a=.72; shot('n2.png',(2*math.sin(a),-2*math.cos(a)+.03,-.02),(0,.03,-.02),50,(800,800),20)
