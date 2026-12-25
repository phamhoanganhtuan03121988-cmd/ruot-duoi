S=.835; EYT=np.array([0,-.0640,1.5853]); mn=list(R['mn']); EC=[(R[f'eye{k}_p'].min(0)+R[f'eye{k}_p'].max(0))/2 for k in 'RL']; EK=1.13
def wp(p): # mắt to hơn chút, chuyển mượt ra xung quanh
    p=np.array(p,float); d=np.zeros_like(p)
    for c in EC: v=p-c; r=np.sqrt(v[:,0]**2+v[:,2]**2+(v[:,1]*.5)**2); k=(EK-1)*ss(.034,.017,r)*(p[:,1]<c[1]+.03); d+=v*k[:,None]
    return p+d
REST=dict(mouthSmileLeft=.34,mouthSmileRight=.34,cheekSquintLeft=.12,cheekSquintRight=.12,mouthDimpleLeft=.1,mouthDimpleRight=.1,browDownLeft=.10,browDownRight=.10)
def lin_(n,c): M=R[n+'_m']; return sum(M[mn.index(k)]*v for k,v in c.items())
def tr(p,n=None): p=np.asarray(p,float); return (wp(p+(lin_(n,REST) if n else 0))-E0)*S+EYT
def mor(n):
    b=tr(R[n+'_p'],n); return np.stack([(wp(R[n+'_p']+lin_(n,REST)+lin_(n,c))-E0)*S+EYT-b for c in C.values()])
