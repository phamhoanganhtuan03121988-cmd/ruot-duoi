# Ảnh mẫu trước (r2) / sau (r1): đổi toạ độ, tạo "tấm sạch" để chiếu lên mô hình
from lib import *
SC=816.; CF,CB,G0=512.,509.,1465.
PV=np.array([0,-.012,1.489]); HSC=.68
def body_fn(p): # chỉnh dáng người mẫu theo ảnh: chân dang, tay gọn, chừa chỗ đế dép
    p=np.atleast_2d(np.asarray(p,float)).copy(); sg=np.where(p[:,0]>=0,1,-1); ax=abs(p[:,0]); z=p[:,2]
    leg=ax<.20; dx=np.interp(z,[0,.10,.30,.50,.78,.92],[.080,.070,.062,.045,.010,0]); arm=(ax>.19)&(z>.65); nx=np.where(arm,.19+(ax-.19)*.96,np.where(leg|(z<.45),ax+dx*np.clip(ax/.05,0,1),ax)); p[:,0]=sg*nx; p[:,2]=np.where((z<.89)&~arm,.034+z*(.89-.034)/.89,np.where(arm&(z<1.30),1.30-(1.30-z)*.95,z))
    ax=abs(p[:,0]); z=p[:,2].copy(); p[:,0]-=sg*np.interp(z,[.80,.95,1.10,1.25,1.42],[0,.012,.035,.055,.050])*ss(.09,.21,ax); p[:,2]-=.036*ss(.06,.15,ax)*ss(1.12,1.36,z); return p
def load(n):
    im=bpy.data.images.load(os.path.abspath(n)); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h,w,4)[::-1,:,:3].astype(np.float64) # hàng 0 = trên, giá trị sRGB
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def fgmask(a): bg=a[:40,:200].reshape(-1,3).mean(0); d=abs(a-bg).max(2); sat=a.max(2)-a.min(2); return (d>.07)|(sat>.10)
def grow(m,n,v=True): # nở (v) / co mặt nạ
    m=m if v else ~m
    for _ in range(n): q=m.copy(); q[1:]|=m[:-1]; q[:-1]|=m[1:]; q[:,1:]|=m[:,:-1]; q[:,:-1]|=m[:,1:]; m=q
    return m if v else ~m
def blur(a,n):
    for _ in range(n): a=(np.roll(a,1,0)+2*a+np.roll(a,-1,0))/4; a=(np.roll(a,1,1)+2*a+np.roll(a,-1,1))/4
    return a
def fill(a,m): # lấp chỗ trống theo kim tự tháp (push-pull)
    L=[(a*m[...,None],m.astype(float))]
    while min(L[-1][1].shape)>2:
        c,w=L[-1]; H,W=w.shape; H2,W2=(H+1)//2*2,(W+1)//2*2; c=np.pad(c,((0,H2-H),(0,W2-W),(0,0)),'edge'); w=np.pad(w,((0,H2-H),(0,W2-W)),'edge'); c2=c.reshape(H2//2,2,W2//2,2,3).sum((1,3)); w2=w.reshape(H2//2,2,W2//2,2).sum((1,3)); k=np.minimum(1,w2)/np.maximum(w2,1e-9); L.append((c2*k[...,None],w2*k))
    o=L[-1][0]/np.maximum(L[-1][1],1e-9)[...,None]
    for c,w in L[-2::-1]:
        H,W=w.shape; yy=(np.arange(H)-.5)/2; xx=(np.arange(W)-.5)/2; y0=np.clip(np.floor(yy).astype(int),0,o.shape[0]-1); x0=np.clip(np.floor(xx).astype(int),0,o.shape[1]-1); y1=np.minimum(y0+1,o.shape[0]-1); x1=np.minimum(x0+1,o.shape[1]-1); fy=np.clip(yy-y0,0,1)[:,None,None]; fx=np.clip(xx-x0,0,1)[None,:,None]; u=(o[y0][:,x0]*(1-fx)+o[y0][:,x1]*fx)*(1-fy)+(o[y1][:,x0]*(1-fx)+o[y1][:,x1]*fx)*fy; o=c+u*(1-np.clip(w,0,1))[...,None]
    return o
def cloth(a,m,box,near=5,mu=None): # vùng khuất: lấp bằng vân vải lấy từ ô mẫu trong ảnh
    y0,y1,x0,x1=box; g=16; q=a[y0-g:y1+g,x0-g:x1+g]; p=a[y0:y1,x0:x1]; mu=np.median(p.reshape(-1,3),0) if mu is None else mu; p=np.clip(p/np.maximum(blur(q,60)[g:-g,g:-g],.02),.7,1.25); p=np.concatenate([p,p[::-1]],0); p=np.concatenate([p,p[:,::-1]],1); H,W=m.shape; t=np.tile(p,(H//p.shape[0]+1,W//p.shape[1]+1,1))[:H,:W]*mu
    w=np.clip(blur(grow(m,near).astype(float),5)*1.0,0,1)[...,None]; w=np.where(m[...,None],1,w*grow(m,near)[...,None]); return np.clip(fill(a,m)*w+t*(1-w),0,1)
def poly(sh,pts):
    yy,xx=np.mgrid[0:sh[0],0:sh[1]]; m=np.zeros(sh[:2],bool); n=len(pts)
    for i in range(n):
        (x0,y0),(x1,y1)=pts[i],pts[(i+1)%n]
        if y0==y1: continue
        m^=((yy>=min(y0,y1))&(yy<max(y0,y1))&(xx<x0+(yy-y0)*(x1-x0)/(y1-y0)))
    return m
def samp(a,u,v): # lấy mẫu bậc ba (u=cột, v=hàng)
    H,W=a.shape[:2]; u=np.clip(u,1,W-3); v=np.clip(v,1,H-3); i=np.floor(u).astype(int); j=np.floor(v).astype(int); fu=(u-i)[...,None]; fv=(v-j)[...,None]
    w=lambda t:(((-.5*t+1)*t-.5)*t,((1.5*t-2.5)*t)*t+1,((-1.5*t+2)*t+.5)*t,((.5*t-.5)*t)*t); wu,wv=w(fu),w(fv); o=0
    for b in range(4):
        r=0
        for c in range(4): r=r+a[j+b-1,i+c-1]*wu[c]
        o=o+r*wv[b]
    return np.clip(o,0,1)
fuv=lambda P:(CF+P[...,0]*SC,G0-P[...,2]*SC); buv=lambda P:(CB-P[...,0]*SC,G0-P[...,2]*SC)
def plates():
    A=load('r2.png'); B=load('r1.png'); H,W=A.shape[:2]; yy,xx=np.mgrid[0:H,0:W]; R={'F':A,'B':B}; out={}
    for k,a in R.items():
        c=CF if k=='F' else CB; du=xx-c; fg=grow(fgmask(a),3,False); r,g,b=a[...,0],a[...,1],a[...,2]; L=.3*r+.59*g+.11*b; rb=r-b
        # quần
        m=fg&(L<.50)&(rb>.04)&(rb<.30)&(yy<1222)&(abs(du)<np.where(yy<880,165,240))&(yy>(752 if k=='F' else 778))
        if k=='F': m&=~poly(a.shape,[(385,740),(470,740),(440,832),(385,832)])
        m=grow(m,2,False); PB=(930,1030,350,440); out['pants'+k]=lin(cloth(a,m,PB)); out['pantsM']=lin(np.median(a[930:1030,350:440].reshape(-1,3),0))
        # áo
        m=fg&(L>.46)&(rb>.07)&(rb<.29)&(yy>300)&(yy<778)
        if k=='F':
            for q in ([(405,238),(612,238),(612,345),(606,470),(530,470),(530,395),(505,392),(503,548),(405,548)],[(380,300),(428,300),(414,640),(355,640)],[(594,300),(648,300),(650,430),(692,560),(692,662),(588,662),(596,520),(604,430)],[(395,596),(600,596),(600,642),(470,642),(440,825),(390,825)],[(310,240),(705,240),(705,345),(310,345)]): m&=~poly(a.shape,q)
            VN=poly(a.shape,[(500,350),(521,350),(516,390),(509,390)])
        else: m&=~poly(a.shape,[(318,265),(700,265),(690,705),(325,705)])
        m&=~((yy>560)&(abs(du)>150)); m=grow(m,2,False); Lb=blur(L,3); m&=Lb>.56; m=grow(grow(m,6,False),3); q=cloth(A,m,(662,722,532,586)) if k=='F' else np.where(m[...,None],a,0)+0; q=q if k=='F' else cloth(np.where(m[...,None],a,A),m,(662,722,532,586),5,np.median(a[m],0)); q=np.where((VN&(k=='F'))[...,None],a,q); out['shirt'+k]=lin(q)
        # da tay chân
        m=fg&(rb>.24)&(L>.42)&(((yy>575)&(yy<835)&(abs(du)>192))|(yy>1240)&(yy<1440)); m=grow(m,3,False); f_=fill(a,m); mu=np.median(a[m],0); w=blur(grow(m,8).astype(float),8)[...,None]; out['skin'+k]=lin(np.clip(np.where(m[...,None],a,f_*w+mu*(1-w)),0,1))
        out['raw'+k]=lin(a)
    a=A; du=xx-CF; r,g,b=a[...,0],a[...,1],a[...,2]; L=.3*r+.59*g+.11*b; hw=np.interp(yy,[110,222,245,261,264],[50,48,38,20,-1]); m=(abs(du-.8)<hw)&(yy>112)
    brow=(yy>149)&(yy<164)&(abs(du-1.2)>7)&(abs(du-1.2)<47); mouth=(yy>211)&(yy<233)&(abs(du)<27); dark=(L<.42)&~brow&~mouth; m&=~grow(dark,2); m&=~grow((r-g>.27)&(g<.45)&(yy>224)&~mouth,2)
    for s in (-1,1): m&=np.hypot((du-1.2-s*25.2)/14.5,(yy-171.6)/8.2)>1
    out['head']=lin(np.clip(fill(a,m),0,1)); out['headm']=m; return out
def project(P,N,F,B,lo=-.30,hi=.30): # trộn trước/sau theo hướng mặt vải
    f=samp(F,*fuv(P)); b=samp(B,*buv(P)); w=ss(lo,hi,-N[...,1])[...,None]; return f*w+b*(1-w)
