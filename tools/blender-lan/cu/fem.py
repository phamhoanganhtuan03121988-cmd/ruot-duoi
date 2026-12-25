# nắn nét nữ: chạy trong fit.py, có h, VV, lap, EYa, ER
def midprof(H,vs):
    b=BVHTree.FromPolygons(H.tolist(),PL_); o=[]
    for v in vs: r=b.ray_cast(Vector((0,-.4,zp(v))),Vector((0,1,0)),.6)[0]; o.append(r.y if r else np.nan)
    return np.array(o)
U_=lambda:h[:,0]*SC
r_e=np.min([np.linalg.norm(h-c,axis=1) for c in EYa],0); off_eye=ss(ER*1.3,ER*2.0,r_e)
# gờ mày phẳng, trán mịn
v_=VV(h); h=lap(h,.8*off_eye*ss(120,140,v_)*ss(172,162,v_)*ss(-.050,-.066,h[:,1])*ss(46,34,abs(U_())),24)
# đường nghiêng
tv=np.array([120,138,156,170,176,184,191,196,199.5,203,207.5,212,218,222.6,228,235.6,241,247,252,256]); tf=np.array([-3.5,.8,2.3,.8,0,3.6,8.2,12.6,14.6,12.6,4.6,3.4,5.0,1.0,2.6,-3.2,-2.9,-3.2,-7,-15])/1000
cur=midprof(h,tv); y0=cur[4]; dy=(y0-tf)-cur; dy=np.where(np.isnan(dy),0,dy); print('MIDpf',(dy*1000).round(1).tolist())
v_=VV(h); u_=abs(U_()); d_=np.interp(v_,tv,dy,left=dy[0],right=dy[-1]); wd=np.interp(v_,[120,160,176,186,199,207,214,222,236,256],[40,30,9,8.5,9,13,19,21,20,22]); w=np.exp(-(u_/wd)**2)*ss(-.03,-.06,h[:,1])*ss(268,256,v_)*off_eye*ss(100,130,v_); h[:,1]+=d_*w
# cánh mũi gọn, má đầy, môi đầy
v_=VV(h); k=np.exp(-((v_-201)/9.)**2)*ss(16,11,abs(U_()))*ss(-.07,-.085,h[:,1]); h[:,0]*=1-.10*k
k=np.exp(-((abs(U_())-31)/13.)**2-((v_-203)/15.)**2)*ss(-.02,-.05,h[:,1]); h[:,1]-=.0040*k
k=np.exp(-((abs(U_())-26)/13.)**2-((v_-230)/12.)**2)*ss(-.02,-.05,h[:,1]); h[:,1]-=.0030*k
# bề ngang mặt, cằm, cổ
VT=np.array([165,182,196,210,220,228,236,243,250]); WT_=np.array([51.,50,48,44.2,40.5,37.,33.,28.,21.]); 
def widths(k):
    global h,M_
    for _ in range(k):
        b=BVHTree.FromPolygons(h.tolist(),PL_); M_=[]
        for a in VT:
            m_=4.
            for u in np.arange(4,66,.7):
                r=b.ray_cast(Vector((u/SC,-.4,zp(a))),Vector((0,1,0)),.8)[0]
                if r is None or r.y>(.004 if a<200 else -.012): break
                m_=u
            M_.append(m_)
        f=np.clip(WT_/np.array(M_),.75,1.3); v_=VV(h); kx=np.interp(v_,VT,f,left=f[0],right=f[-1]); w=np.maximum(ss(4,24,abs(U_())),ss(215,232,v_))*ss(.050,.0,h[:,1])*ss(140,166,v_)*ss(272,254,v_); h[:,0]*=1+(kx-1)*w
        h=lap(h,.5*ss(222,238,VV(h))*ss(280,258,VV(h))*ss(.03,.0,h[:,1]),2)
def taubin(w,k):
    global h
    for _ in range(k): h=lap(h,.6*w,1); h=lap(h,-.63*w,1)
def fillface(k): # hàm và cằm tròn: mặt trước theo khối elip, giữ nguyên môi
    b=BVHTree.FromPolygons(h.tolist(),PL_); v_=VV(h); u=abs(U_()); K=np.zeros(len(h)); T=np.zeros((len(h),1))
    for i in np.nonzero((v_>203)&(v_<256)&(h[:,1]<.0)&(u<50))[0]:
        r=b.ray_cast(Vector((h[i,0],-.4,h[i,2])),Vector((0,1,0)),.8)[0]
        if r is None or abs(r.y-h[i,1])>.0025: continue
        W_=np.interp(v_[i],VT,WT_*1.04); yb=y0-np.interp(v_[i],[200,214,228,247,252,258],[4,2.5,.5,-2.5,-6,-14])/1000; q=min(1,u[i]/W_); T[i,0]=np.clip(yb+.050*(1-math.sqrt(max(0,1-q**2.4)))-h[i,1],-.022,.022); K[i]=.6*float(ss(17,30,u[i]+max(0,v_[i]-232)*1.4+max(0,212-v_[i])))*float(ss(203,214,v_[i])*ss(.0,-.02,h[i,1]))
    z0=((v_<198)|(v_>275)|(h[:,1]>.015)); d=np.zeros((len(h),1))
    for _ in range(140):
        S1=np.zeros_like(d); np.add.at(S1,eh[:,0],d[eh[:,1]]); np.add.at(S1,eh[:,1],d[eh[:,0]]); d=S1/dh[:,None]; d+=(T-d)*K[:,None]; d[z0]=0
    h[:,1]+=k*d[:,0]
widths(2); fillface(.9); widths(1); fillface(.9); v_=VV(h); taubin(ss(222,238,v_)*ss(285,262,v_)*ss(.04,.01,h[:,1])*ss(4,12,abs(v_-226)+abs(U_())*.6),12); widths(1)
print('MIDwd',np.round(M_,1).tolist())
v_=VV(h); q=(abs(v_-285)<4); n0=abs(U_()[q]).max(); w=ss(252,272,v_)*ss(345,310,v_); h[:,0]*=1+(30./n0-1)*w; q=(abs(v_-285)<5); yc=(h[q,1].min()+h[q,1].max())/2; hd=(h[q,1].max()-h[q,1].min())/2; print('MIDneck',n0,yc,hd); w=np.maximum(w,ss(226,256,v_)*ss(-.015,.03,h[:,1])*ss(345,310,v_)); h[:,1]=h[:,1]+(yc+(h[:,1]-yc)*min(1,.040/hd)-h[:,1])*w
h=lap(h,.5*ss(236,250,VV(h))*ss(300,280,VV(h)),14); h=lap(h,.35*off_eye*ss(-.01,-.03,h[:,1])*ss(24,32,abs(U_()))*ss(150,165,VV(h)),10)

v_=VV(h); h=lap(h,.5*ss(202,212,v_)*ss(272,258,v_)*ss(23,31,abs(U_())+np.maximum(0,v_-234)*1.5)*ss(.045,.015,h[:,1]),22); widths(1)
z=h[:,2]; h[:,2]=z+.042*ss(1.628,1.676,z); h=lap(h,.6*ss(1.632,1.65,h[:,2]),25); print('MIDcr',h[:,2].max())
