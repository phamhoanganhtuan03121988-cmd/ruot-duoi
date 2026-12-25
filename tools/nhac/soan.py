# Soạn nhạc cố đô: đàn tranh, đàn bầu, sáo trúc (tổng hợp) + trống lễ hội thật. python soan.py run|chase|menu|fx, kết quả ở thư mục ra/, chép vào assets/sfx
import numpy as np, subprocess, sys
SR=44100; rg=np.random.default_rng(9); TAU=2*np.pi
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('ra',exist_ok=True)
load=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',{'gong':'../../assets/sfx/gong'}.get(f,f)+'.mp3','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
drum,dong,xu,gong=map(load,('trong','dong','xu','gong'))
hz=lambda m:440*2**((m-69)/12)
def cut(x,t,l,f=.03):
    s=x[int(t*SR)-90:int((t+l)*SR)].copy(); n=int(f*SR); s[-n:]*=np.linspace(1,0,n); s[:60]*=np.linspace(0,1,60); return s/np.abs(s).max()
BOOM=[cut(drum,8.01,.58,.12),cut(drum,9.74,.52,.12),cut(drum,4.9,.43,.12)]; RIM=[cut(drum,1.52,.28,.1),cut(drum,1.31,.2,.08),cut(drum,.82,.18,.08)]; DS=cut(dong,6.26,.5,.2)
def lp(x,fc): # lọc thông thấp mềm bằng FFT
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(f/fc)**4)**.5,len(x))
C={}
def tranh(m,d=1.6,bend=0,vib=0,bright=1.):
    k=(m,d,bend,vib,bright)
    if k not in C:
        n=int(d*SR); t=np.arange(n)/SR; f0=hz(m); b=bend*np.exp(-t/.045)+vib*np.sin(TAU*5.6*t)*np.clip((t-.12)/.2,0,1)*.28; ph=np.cumsum(f0*2**(b/12))/SR*TAU; o=np.zeros(n); p=.13
        for h in range(1,26):
            fh=h*np.sqrt(1+.00018*h*h)
            if f0*fh>15000: break
            o+=np.sin(ph*fh+h*.7)*np.sin(np.pi*h*p)/h**(1.05/bright)*np.exp(-t*(1.5+f0/420+.10*h**1.5))
        nz=rg.normal(size=n)*np.exp(-t/.004); o=o/np.abs(o).max()+lp(nz,5200)*.10; o[:40]*=np.linspace(0,1,40); o[-1500:]*=np.linspace(1,0,1500); C[k]=o
    return C[k]
def bau(m,d,frm=None): # đàn bầu: vuốt cần
    n=int((d+.5)*SR); t=np.arange(n)/SR; g=(0 if frm is None else frm-m)*np.exp(-(t/.13)**2); v=np.sin(TAU*5.2*t)*np.clip((t-.25)/.5,0,1)*.30; ph=np.cumsum(hz(m)*2**((g+v)/12))/SR*TAU; o=sum(a*np.sin(ph*h+h)*np.exp(-t*(.55+.5*h)) for h,a in((1,1),(2,.42),(3,.22),(4,.10),(5,.06),(7,.03))); o*=np.clip(t/.006,0,1)*np.clip((d+.5-t)/.4,0,1); return o/1.4
def sao(m,d,grace=0):
    n=int((d+.08)*SR); t=np.arange(n)/SR; g=grace*np.exp(-(t/.05)**2); v=np.sin(TAU*5.4*t+.5)*np.clip((t-.18)/.3,0,1)*.22; ph=np.cumsum(hz(m)*2**((g+v)/12))/SR*TAU; e=np.clip(t/.045,0,1)*np.clip((d+.08-t)/.09,0,1)*(1+.10*v/.22); o=sum(a*np.sin(ph*h) for h,a in((1,1),(2,.34),(3,.14),(4,.05))); nz=rg.normal(size=n); nz=nz-lp(nz,1400); nz=lp(nz,6000); return (o/1.35+nz*.045+nz*.16*np.exp(-t/.03))*e
def bas(m,d):
    n=int(d*SR); t=np.arange(n)/SR; o=sum(np.sin(TAU*hz(m)*h*t)*np.exp(-t*(1.8+h*1.3))/h for h in range(1,7)); o*=np.clip(t/.004,0,1)*np.clip((d-t)/.05,0,1); return o/1.8
def pad(ms,d):
    n=int(d*SR); t=np.arange(n)/SR; o=np.zeros(n)
    for m in ms:
        for q in(-.06,.05):
            for h in range(1,8): o+=np.sin(TAU*hz(m+q)*h*t+rg.random()*6)/h**1.7
    return o/len(ms)/3*np.clip(t/(d*.3),0,1)*np.clip((d-t)/(d*.3),0,1)
def wood(f=1900,d=.09): n=int(d*SR); t=np.arange(n)/SR; return (np.sin(TAU*f*t)*np.exp(-t*70)+.5*np.sin(TAU*f*1.51*t)*np.exp(-t*110)+rg.normal(size=n)*.25*np.exp(-t*600))
BPM=152 # nhịp lúc chạy; đổi thì sửa LEN trong src/audio.js
class Mix:
    def __init__(s,P): s.n=int(round(P*SR)); s.d=np.zeros((s.n,2)); s.w=np.zeros((s.n,2))
    def put(s,t,x,g=1,pan=0,wet=.25): # cộng vòng: đuôi âm tràn về đầu vòng lặp
        i=(int(round(t*SR))+np.arange(len(x)))%s.n; a=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g*1.3; np.add.at(s.d,i,a); np.add.at(s.w,i,a*wet)
    def out(s,rt=1.5):
        n=min(s.n,int(rt*1.6*SR)); t=np.arange(n)/SR; r=np.zeros((s.n,2))
        for c in(0,1): r[:n,c]=lp(rg.normal(size=n),4200)*np.exp(-t*6.9/rt)*np.clip(t/.012,0,1)
        r/=np.sqrt((r**2).sum(0)); W=np.fft.irfft(np.fft.rfft(s.w,axis=0)*np.fft.rfft(r,axis=0),s.n,axis=0); return s.d+W
def save(x,name,rms,loop=True,br='112k'):
    x=x-x.mean(0); x*=rms/np.sqrt((x**2).mean()); k=.80; x=np.where(abs(x)>k*.7,np.sign(x)*(k*.7+(k*.3)*np.tanh((abs(x)-k*.7)/(k*.3))),x)
    y=np.concatenate([x,x[:int(.4*SR)]]) if loop else x
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','44100','-ac',str(1 if y.ndim==1 else 2),'-i','-','-b:a',br,f'ra/{name}.mp3'],input=y.astype('<f4').tobytes(),check=True); print(name,len(x)/SR,'dinh',round(abs(x).max(),2),'rms',round(float(np.sqrt((x**2).mean())),3))
NAM=[0,3,5,7,10]; BAC=[0,2,5,7,9]
deg=lambda d,S=NAM,b=62:b+12*(d//5)+S[d%5]
r=None
T=[(3,1),(4,.5),(5,1.5),(4,.5),(3,.5),(2,1),(3,.5),(2,.5),(1,1),(0,1),(2,1),(3,.5),(4,1.5),(3,.5),(2,.5),(3,3),(r,1),(5,1),(6,.5),(7,1.5),(6,.5),(5,.5),(4,1),(5,.5),(4,.5),(3,1),(2,1),(1,.5),(2,.5),(3,1),(4,.5),(3,.5),(1,1),(0,3),(r,1)]
T2=[(2,1.5),(3,.5),(4,1),(5,1),(4,.5),(3,.5),(2,1),(3,2),(5,1.5),(4,.5),(3,1),(4,1),(3,.5),(2,.5),(1,1),(2,2),(2,1.5),(3,.5),(5,1),(6,1),(7,1),(6,.5),(5,.5),(4,2),(3,.5),(4,.5),(5,1),(3,1),(1,1),(0,3),(r,1)]
assert sum(b for _,b in T)==32==sum(b for _,b in T2)
RT=[0,0,1,-1,0,2,3,0]; RB=[2,0,3,0,2,0,3,0]
def gliss(M,t,S,a,b,dt,g,pan=.15):
    for i,d in enumerate(range(a,b,1 if b>a else -1)): M.put(t+i*dt,tranh(deg(d,S),1.1),g*(.55+.45*i/abs(b-a)),pan,.35)
# ---------- lúc chạy: 152 nhịp/phút, 32 ô ----------
def run():
    LOW=lp(slow(BOOM[0],.62),260); LOW/=abs(LOW).max()
    B=60/BPM; P=128*B; M=Mix(P); H=lambda:1+rg.uniform(-.12,.12); J=lambda:rg.uniform(-.004,.004)
    for sec in range(4):
        S=BAC if sec==3 else NAM; R=RB if sec==3 else RT; s0=sec*32
        for bar in range(8):
            t0=(s0+bar*4)*B; q=R[bar]
            for i,(o,a) in enumerate(zip([0,3,5,3,6,5,3,5],[1,.55,.7,.5,.85,.55,.7,.5])): M.put(t0+i*B/2+J()+.004,tranh(deg(q+o,S,50),.9),.20*a*H()*(1.25 if sec==0 else .85),-.35,.22)
            if sec in(0,2) or bar%4==3: # chạy nốt móc kép đối đáp
                if bar%2: 
                    for i,o in enumerate([5,6,8,6,5,3]): M.put(t0+(2.5+i*.25)*B+J()+.004,tranh(deg(q+o,S),.7),.15*H(),.35,.3)
            for bt,l,g in((0,1.4,1),(1.5,.9,.7),(3,.9,.75)): M.put(t0+bt*B,bas(deg(q,S,38),l*B),.42*g,0,.05)
            M.put(t0,pad([deg(q,S,50),deg(q,S,50)+7],4.3*B),.10,0,.5)
            # trống cái dồn móc kép, cuối mỗi 4 ô có câu dồn, trống trầm nện phách mạnh
            hit=((0,1),(.75,.6),(1,.5),(1.5,.8),(2,.95),(2.75,.65),(3,.75),(3.5,.8)) if bar%4!=3 else ((0,1),(.75,.6),(1.5,.8),(2,.9),(2.25,.55),(2.5,.7),(2.75,.65),(3,.95),(3.25,.75),(3.5,1),(3.75,.9))
            for bt,g in hit: M.put(t0+bt*B+J()+.004,BOOM[rg.integers(3)],.62*g*H(),rg.uniform(-.15,.15),.16)
            for bt,g in((0,1),(2,.8)): M.put(t0+bt*B,LOW,.55*g,0,.12)
            for i in range(16): M.put(t0+i*B/4+J()+.004,RIM[rg.integers(1,3)],.15*(1 if i%4==2 else .42 if i%2 else .6)*H(),.4*(-1)**(i//2),.16)
            if bar%2==0: M.put(t0,DS,.26,0,.35)
            for bt in(1,3): M.put(t0+bt*B+J()+.004,wood(1750),.15*H(),-.5,.3); M.put(t0+bt*B,RIM[0],.17,.25,.25)
        t=s0
        L={0:[],1:T,2:T,3:T2}[sec]
        for d,b in L:
            if d is not None:
                if sec in(1,3): M.put(t*B,sao(deg(d+5,S),b*B*.96,rg.choice([-2,-2,2]) if b>=1 else 0),.27,.12,.42)
                if sec in(2,3):
                    g=.37 if sec==2 else .21; M.put(t*B,tranh(deg(d+5,S),1.6,-1.5 if d%5 in(1,4) and b>=1 else 0,1 if b>=1 else 0),g,.05,.3); M.put(t*B,tranh(deg(d,S),1.6),g*.55,-.1,.3)
                    if b>=1.5: 
                        for i in range(int(b*4)-2): M.put((t+.5+i*.25)*B,tranh(deg(d+5,S),.5),g*.30*(.5+.5*i/(b*4)),.05,.3)
            t+=b
        gliss(M,(s0-1)*B+P if sec==0 else (s0-1)*B,S,0,14,B/14,.17); M.put(s0*B,gong,.16 if sec else .24,0,.3)
    save(M.out(1.3),'music',.165); return P
# ---------- bị rượt: cùng nhịp, 8 ô, chỉ trống và nền căng ----------
def chase(P0):
    B=60/BPM; P=P0/4; M=Mix(P)
    for bar in range(8):
        t0=bar*4*B
        for i in range(16): M.put(t0+i*B/4+rg.uniform(0,.006),BOOM[rg.integers(3)],(.70 if i in(0,3,6,8,11,14) else .30)*rg.uniform(.85,1.1),rg.uniform(-.35,.35),.2)
        for i in range(8): M.put(t0+(i*.5+.25)*B,RIM[rg.integers(1,3)],.16,.5*(-1)**i,.2)
        M.put(t0,DS,.35,0,.4); n=int(4*B*SR); t=np.arange(n)/SR; a=(.55+.45*np.sin(TAU*t/(B/2)-1.57))
        for m,g in((38,.34),(39,.16 if bar%4>1 else .06),(50,.12)): M.put(t0,sum(np.sin(TAU*hz(m)*h*t)/h**1.2 for h in range(1,9))*a*np.clip(t/.05,0,1)*np.clip((4*B-t)/.05,0,1)*.5,g,0,.1)
    M.put(0,gong,.30,0,.3); save(M.out(1.0),'chase',.17)
# ---------- màn hình chính: 66 nhịp/phút, đàn bầu dẫn, 16 ô ----------
def menu():
    B=60/66; P=64*B; M=Mix(P); t=0; pv=None
    for d,b in T:
        b2=b*2
        if d is not None:
            m=deg(d,NAM); M.put(t*B,bau(m,b2*B,pv if pv is not None and abs(pv-m)<=5 and b>=1 else None),.40,-.05,.45); pv=m
        else:
            for i,x in enumerate([5,6,7,6]): M.put((t+i*.5)*B,sao(deg(x+(0 if t<34 else -1),NAM,74-12),.5*B if i<3 else B*.9,-2 if i==0 else 0),.13,.35,.55)
        t+=b2
    for bar in range(16):
        t0=bar*4*B; q=RT[bar//2]
        for i,o in enumerate([0,3,5,6,8,6,5,3] if bar%2==0 else [0,5,6,8,10,8,6,5]): M.put(t0+i*B/2+rg.uniform(0,.018),tranh(deg(q+o,NAM,50),2.2,0,1 if i==4 else 0,.92),.17*(1 if i==0 else .62)*rg.uniform(.85,1.1),.3,.45)
        M.put(t0,pad([deg(q,NAM,50),deg(q,NAM,50)+7,deg(q,NAM,62)],4.6*B),.13,0,.6); M.put(t0,bas(deg(q,NAM,38),3.4*B),.26,0,.1)
        if bar%2==0: M.put(t0,BOOM[0],.22,0,.5)
        if bar%4==3: [M.put(t0+(3+i*.25)*B,BOOM[2],.08+.03*i,0,.5) for i in range(4)]
        M.put(t0+2*B,wood(1500),.05,-.5,.6)
        if bar%8==7: gliss(M,t0+3*B,NAM,0,12,B/12,.12,.3)
    M.put(0,gong,.22,0,.5); save(M.out(2.4),'menu',.115); return P
# ---------- tiếng động ----------
def add(L,d):
    n=int(d*SR); o=np.zeros(n)
    for t,x,g in L: i=int(t*SR); x=x[:n-i]; o[i:i+len(x)]+=x*g
    o[-3000:]*=np.linspace(1,0,3000); return o
def slow(x,k): i=np.arange(0,len(x)-1,k); return np.interp(i,np.arange(len(x)),x)
def fx():
    ck=xu[int(.405*SR):int(.98*SR)].copy(); ck[-6000:]*=np.linspace(1,0,6000); ck/=abs(ck).max(); ck=slow(ck,.60)
    t=np.arange(int(.5*SR))/SR; ring=sum(a*np.sin(TAU*f*t)*np.exp(-t*k) for f,a,k in((2349,1,9),(3560,.6,12),(5210,.4,17),(7040,.2,24)))
    save(add([(0,ck,.7),(0,ring,.22),(0,tranh(86,.45),.35)],.5),'coin',.12,False)
    save(add([(i*.045,tranh(deg(d,NAM,74),1.1),.35+.03*i) for i,d in enumerate(range(0,11))]+[(.5,ring,.25)],1.7),'gem',.11,False)
    save(add([(i*.035,tranh(deg(d,NAM,62),1.2),.35) for i,d in enumerate(range(0,13))]+[(.45,tranh(86,1.2,0,1),.5),(.45,BOOM[0],.55)],1.6),'power',.13,False)
    save(add([(0,wood(1500,.1),1)],.12),'click',.10,False)
import threading
Pr=round(128*60/BPM*SR)/SR; print('P',Pr,64*60/66)
{'run':run,'chase':lambda:chase(128*60/BPM),'menu':menu,'fx':fx}[sys.argv[1]]()
