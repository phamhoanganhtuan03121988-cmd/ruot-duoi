# ===== bím tóc 3 lọn, vắt sau vai phải =====
def cat(P,t):
    x=np.clip(t,0,1)*(len(P)-1); i=min(int(x),len(P)-2); f=x-i; g=lambda j:P[max(0,min(len(P)-1,j))]; return .5*((2*g(i))+(g(i+1)-g(i-1))*f+(2*g(i-1)-5*g(i)+4*g(i+1)-g(i+2))*f*f+(3*g(i)-3*g(i+1)+g(i+2)-g(i-1))*f**3)
qs=np.linspace(0,1,60); CL=np.array([cat(PC,q) for q in qs]); T=np.gradient(CL,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; U=np.array([.75,.55,.35]); FR=[]
for t in T: U=U-t*(U@t); U/=np.linalg.norm(U); FR.append((U.copy(),np.cross(t,U)))
FR=np.array(FR); jq=[0,2/7,3/7,4/7,5/7,6/7]
def tw_(q):
    w=np.zeros(len(BN)); i=int(np.searchsorted(jq,q,side='right'))-1
    if q<.05: w[bi['head']]=1-q/.05
    f=float(ss(-.5,.5,(q-jq[i])/(1/7))) if i>0 else 1; r=1-w.sum()
    if i==0: w[bi['p0']]+=r
    else: w[bi[f'p{i}']]+=r*f; w[bi[f'p{i-1}']]+=r*(1-f)
    return w
def at_(q): return np.array([np.interp(q,qs,CL[:,k]) for k in range(3)]),[np.array([np.interp(q,qs,FR[:,m,k]) for k in range(3)]) for m in (0,1)]
wd=lambda q:np.interp(q,[0,.10,.35,.6,.80],[.019,.023,.0225,.0195,.0135]); QE=.80; NT=5.2
for k_ in range(3):
    for j in range(17): # mỗi lọn gồm nhiều sợi to
        a0=j*2.4; rr=math.sqrt((j+.5)/17); P=[];N=[];Wg=[]; n=84
        for i in range(n):
            q=QE*i/(n-1); th=2*np.pi*(q/QE*NT+k_/3); w=wd(q); c,e=at_(q); ctr=c+e[0]*w*.98*math.sin(th)+e[1]*w*.50*math.sin(2*th)
            tx=math.cos(th); sc=w*.60; o=e[0]*math.cos(a0+q*3)*rr*sc*(1-.25*abs(tx))+e[1]*math.sin(a0+q*3)*rr*sc*.85; P.append(ctr+o); d=o/(np.linalg.norm(o)+1e-9); N.append(d); Wg.append(tw_(q))
        lock(P,R.uniform(.0048,.0066)*(1.25 if rr<.5 else 1),.0040,N,6,-1 if rr<.35 else R.random(),.8,.75,Wg)
for i in range(40): # chỏm đuôi
    th=i*2.4; rr=math.sqrt((i+.5)/40); P=[];N=[];Wg=[]; L=R.uniform(.82,1.0)
    for j in range(12): q=.795+(1.0-.795)*L*j/11; c,e=at_(q); s=(q-.795)/.205; r_=np.interp(s,[0,.25,.6,1],[.0085,.0155,.0150,.004]); d=e[0]*math.cos(th+s)+e[1]*math.sin(th+s); P.append(c+d*r_*rr); N.append(d); Wg.append(tw_(q))
    lock(P,.0042,.0030,N,5,R.random(),.6,0,Wg)
for i in range(26): # sợi tơ tuột khỏi bím
    q0=R.uniform(.02,.7); th=R.uniform(0,6.28); P=[];N=[];Wg=[]
    for j in range(8): q=q0+.09*j/7; c,e=at_(q); d=e[0]*math.cos(th+j*.12)+e[1]*math.sin(th+j*.12); P.append(c+d*(wd(q)*1.35+.006*math.sin(j/7*3.14))); N.append(d); Wg.append(tw_(q))
    lock(P,.0011,.0009,N,4,R.random(),.3,0,Wg)
