S=.835; EYT=np.array([0,-.0640,1.5853]); mn=list(R['mn']); EC=[(R[f'eye{k}_p'].min(0)+R[f'eye{k}_p'].max(0))/2 for k in 'RL']; EK=1.13
def wp(p): # mắt to hơn chút, chuyển mượt ra xung quanh
    p=np.array(p,float); d=np.zeros_like(p)
    for c in EC: v=p-c; r=np.sqrt(v[:,0]**2+v[:,2]**2+(v[:,1]*.5)**2); k=(EK-1)*ss(.034,.017,r)*(p[:,1]<c[1]+.03); d+=v*k[:,None]
    return p+d
ZE=1.5853
def ip(x,xs,ys): return np.interp(x,xs,ys)
def fw(p): # nắn theo số đo ảnh gốc (hệ Tí, mét)
    p=np.array(p,float); x,y,z=p[:,0].copy(),p[:,1].copy(),p[:,2]-ZE; ax=np.abs(x); fr=ss(.0,-.030,y)
    # hàm và cổ rộng hơn
    f=ip(-z,[.030,.050,.070,.0934,.109,.123,.150,.180],[0,.045,.080,.105,.095,.08,.09,0]); jw=x*f*ss(.026,.052,ax)
    # mũi rộng, thấp hơn; miệng hạ theo
    nw=.07*ss(.018,.036,-z)*ss(.064,.052,-z)*ss(.036,.020,ax)*fr*ss(-.055,-.072,y); dz=-ip(-z,[.012,.040,.080,.118],[0,.0062,.0060,0])*ss(.062,.036,ax)*fr
    p[:,0]=x+jw+x*nw; p[:,2]+=dz
    x,y,z=p[:,0].copy(),p[:,1].copy(),p[:,2]-ZE; ax=np.abs(x); fr=ss(-.030,-.050,y)
    # miệng lùi vào cho hết hô
    p[:,1]+=.0034*np.exp(-((z+.075)/.017)**2)*ss(.044,.016,ax)*fr
    # cằm thon, đưa ra và rõ nét
    tp=ss(-.080,-.112,z)*ss(-.150,-.128,z)*fr; p[:,0]-=x*.15*tp*ss(.006,.026,ax)
    p[:,1]-=.0040*np.exp(-((z+.111)/.0095)**2)*ss(.026,.006,ax)*fr; p[:,1]+=.0012*np.exp(-((z+.094)/.005)**2)*ss(.022,.008,ax)*fr
    return p
REST=dict(mouthSmileLeft=.24,mouthSmileRight=.24,browDownLeft=.10,browDownRight=.10)
def lin_(n,c): M=R[n+'_m']; return sum(M[mn.index(k)]*v for k,v in c.items())
def tr(p,n=None): p=np.asarray(p,float); return fw((wp(p+(lin_(n,REST) if n else 0))-E0)*S+EYT)
def mor(n):
    b=tr(R[n+'_p'],n); return np.stack([fw((wp(R[n+'_p']+lin_(n,REST)+lin_(n,c))-E0)*S+EYT)-b for c in C.values()])
