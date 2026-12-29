import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from skin import *; from ref import *; from rig import *; import time,json,struct
T0=time.time(); tick=lambda s: print('T',s,round(time.time()-T0,1),flush=True)
SZ=int(os.environ.get('SZ','2048')); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('h.blend')); D=bpy.data.objects; SC=bpy.context.scene; gpu(); SCL=816.
with bpy.data.libraries.load(os.path.abspath('b.blend')) as (a,b): b.objects=['shirt','pants','props','body']
for o in b.objects: SC.collection.objects.link(o)
with bpy.data.libraries.load(os.path.abspath('hair.blend')) as (a,b): b.objects=['hair']
SC.collection.objects.link(b.objects[0]); bpy.context.view_layer.update()
TS=np.array([1.10,1.,.95]); TB=np.array([0,0,(1465-171.4)/816]); TO=np.array([0,-.018,1.50]); TWf=lambda p:(np.asarray(p,float)-TB)*TS+TO
def only_(ns): # chỉ hiện các vật này khi nướng bóng
    for o in D:
        if o.type=='MESH': o.hide_render=o.name not in ns
WT={}
for n in ('shirt','pants','props','body','hair'):
    o=D[n]; P=co(o); W=np.zeros((len(P),len(BN))); G0={g.index:bi[g.name] for g in o.vertex_groups if g.name in bi}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in G0: W[v.index,G0[g.group]]=g.weight
    f=W.sum(1)<.01; W[f]=bw(P[f]) if f.any() else W[f]; WT[n]=W/W.sum(1)[:,None]; print('NOW',n,int(f.sum()))
z=TWf(co(D['head']))[:,2]; W=np.zeros((len(z),len(BN))); k=ss(1.365,1.415,z); W[:,bi['head']]=k; W[:,bi['chest']]=1-k; WT['head']=W
for n in ('shirt','pants','body','props'): pack(D[n],.003,True)
pack(D['head']); tick('uv'); A3=lambda c:np.array(srgb(c)); os.makedirs('out',exist_ok=True)
def save(nm,im,q=88): im.filepath_raw=os.path.abspath(f'out/{nm}.jpg'); im.file_format='JPEG'; SC.render.image_settings.quality=q; im.save()
def fin(o,n,c,h,rough,k=.10,sss=0,sz=SZ): im=toimg(n+'_c',np.clip(c,0,1)); nm=toimg(n+'_n',nmap(h,sz,k),False); o.data.materials.clear(); o.data.materials.append(texmat(n,im,rough,nm,sss,0)); save(n+'_c',im); save(n+'_n',nm,86); tick(n)
exec(open('lmk.py',encoding='utf8').read())
# ===== mặt: chiếu ảnh chính diện của Lan =====
IMG=load('r6.png'); u2X=lambda u:210+(604.8+u/.1215)/4; v2Y=lambda v:160+(528+(v-171.4)/.14075)/4
def faceplate():
    a=IMG[140:470,180:530]; H,W=a.shape[:2]; yy,xx=np.mgrid[0:H,0:W]; X=(xx+180-210)*4.; Y=(yy+140-160)*4.; L_=a@[.3,.59,.11]; r,g=a[...,0],a[...,1]; du=X-604.8
    hw=np.interp(Y,[125,200,300,420,560,700,820,900,980,1040,1090,1112],[90,190,240,300,385,392,372,335,265,190,90,0]); m=(abs(du)<hw)&(Y>128)
    brow=np.zeros(m.shape,bool)
    for p in ([(262,392),(350,384),(520,432)],[(688,432),(860,384),(945,392)]): brow|=(abs(Y-np.interp(X,[q[0] for q in p],[q[1] for q in p]))<30)&(X>p[0][0])&(X<p[2][0])
    eye=(np.hypot((X-385)/150,(Y-512)/85)<1)|(np.hypot((X-820)/150,(Y-512)/85)<1); mouth=(abs(Y-905)<58)&(abs(du)<160); nose=(abs(Y-770)<40)&(abs(du)<95)
    dark=(L_<.52)&~brow&~mouth&~nose&~eye; hairst=(eye|brow)&(L_<.45)&(abs(du)>np.interp(Y,[340,420,470,520,600],[330,322,348,345,330])); dark|=hairst; m&=~grow(dark,3)
    for ex in (390,815): m&=np.hypot((X-ex)/98.,(Y-522)/46.)>1
    q=fill(a,m); s0=np.median(a[330-140:352-140,300-180:325-180].reshape(-1,3),0)
    for ex in (390,815): # da quanh mắt chuyển dần cho khớp màu mí
        d=np.hypot((X-ex)/118.,(Y-520)/88.); k=ss(1.75,1.12,d)*ss(395,425,Y-(abs(X-604.8)-210)*0); tg=s0*np.where((Y<520)[...,None],np.array([.955,.885,.84]),np.array([.985,.955,.93])); k=k*(1-np.clip(blur(grow(brow,2).astype(float),4),0,1)); q=q*(1-k[...,None])+tg*k[...,None]
    for sg in (-1,1): # đuôi viền mắt
        X_=(X-604.8)*sg; t=(X_-288)/(352-288); yc=506-20*np.clip(t,0,1.2)-8*np.clip(t,0,1)**2; th=13*(1-np.clip(t,0,1))**.8+.5; k=ss(3,-3,abs(Y-yc)-th)*ss(-.35,-.15,t)*ss(1.03,.97,t); q=q*(1-k[...,None])+np.array([.10,.06,.05])*k[...,None]
    return lin(np.clip(q,0,1)),m
FP,FM=faceplate(); SK=np.median(lin(IMG)[330:352,300:325].reshape(-1,3),0); SKN=np.median(lin(IMG)[240:252,345:375].reshape(-1,3),0); SK=(.5*SK+.5*SKN); WM=np.array([1.,.93,.84]); FP=FP*WM; SK=SK*WM; print('MIDsk',SK,SKN)
im=toimg('fp',FP); save('../fp',im)
def scalp(P): # chân tóc
    q=TWf(P); a=np.arctan2(q[...,0],-(q[...,1]+.004)); z=np.interp(abs(a),[0,.10,.35,.55,.75,.95,1.3,1.6,1.85,2.05,2.5,3.15],[1.560,1.564,1.563,1.549,1.529,1.512,1.504,1.524,1.500,1.462,1.434,1.426]); return ss(-.003,.007,q[...,2]-z+.008*np.exp(-(a/.14)**2))*(abs(q[...,0])<.079)
def headtex(o,S): # da sạch: một màu nền ấm, ửng nhẹ theo khối mặt; chỉ lấy lông mày và màu môi từ ảnh
    P=bake(o,S,'pos'); N=bake(o,S,'nrm'); W_=TWf(P); x=W_[...,0]*1000; y=W_[...,1]*1000+87.5; z=(W_[...,2]-1.5)*1000; ax=abs(x); fr=ss(-.05,.35,-N[...,1])*ss(62,45,y)
    c=np.ones(P.shape)*SK*np.array([1.03,.98,1.04]); c*=(1+.018*fbm(P,40)+.012*ns(P,600))[...,None]; rd=lambda q,k,t=(1.04,.70,.60): mixc(q,SK*np.array(t),k)
    c=rd(c,.80*np.exp(-((ax-43)/17.)**2-((z+27)/13.)**2)*fr); c=rd(c,.22*np.exp(-(x/11.)**2-((z+35)/8.)**2)*fr); c=rd(c,.34*ss(72,80,ax)*(z<18)*(z>-60)); c=rd(c,.10*np.exp(-(x/16.)**2-((z+90)/9.)**2)*fr); c=mixc(c,SK*np.array([1.05,1.08,1.10]),.30*np.exp(-(x/30.)**2-((z-45)/22.)**2)*fr); c*=(1-.22*ss(-92,-104,z)*(y>-20))[...,None]
    li=bake(o,S,'@lidd'); a,b,k=li[...,0],li[...,1],li[...,2]; c=mixc(c,SK*np.array([.90,.68,.58]),.45*k*ss(.55,.30,a)*ss(.02,.08,a)); c=mixc(c,SK*np.array([.62,.36,.28]),.55*k*np.exp(-((a-CR)/.045)**2)); c=rd(c,.30*k*ss(.0,.03,b)*ss(.30,.05,b),(.98,.74,.66)); c=mixc(c,SK*np.array([.80,.46,.38]),.6*k*(a<.012)*(b<.02))
    # lông mày
    u=x/1.1*.816; v=171.4-z/.95*.816; f=samp(IMGL,u2X(u),v2Y(v)); L_=f@[.3,.59,.11]; X=604.8+u/.1215; Y=528+(v-171.4)/.14075; m=np.zeros(X.shape)
    for p in ([(240,408),(350,382),(530,436)],[(680,436),(860,382),(965,408)]): px_=[q[0] for q in p]; m=np.maximum(m,ss(34,22,abs(Y-np.interp(X,px_,[q[1] for q in p])))*ss(px_[0]-12,px_[0]+6,X)*ss(px_[2]+12,px_[2]-6,X))
    tb=(ax-13)/42.; bz=np.interp(tb,[0,.25,.5,.68,.85,1.],[17.2,19.8,22.2,23.4,22.9,20.9]); bh=np.interp(tb,[-.05,.05,.30,.65,1.,1.05],[.4,2.35,2.75,2.0,.6,.1]); hr=.5+.5*np.sin((ax*.9+(z-bz)*1.5)*2.9+3*ns(P,160)); bw_=ss(1.15,.55,abs(z-bz)/bh)*ss(-.05,.08,tb)*ss(1.05,.9,tb)*fr; c=mixc(c,'#2f1f1a',bw_*(.72+.24*hr))
    # môi: theo hình môi trong ảnh, viền mềm
    rb=(f[...,0]-f[...,1])/np.maximum(f[...,0],.05); lm=np.zeros(X.shape); xx=(X-604.8)/150.; ce=np.interp(abs(X-604.8),[0,75,148],[908,902,868]); hu=np.interp(abs(X-604.8),[0,16,38,75,115,148],[44,49,50,37,17,3]); hl=np.interp(abs(X-604.8),[0,40,80,115,148],[44,41,31,16,2]); lm=ss(5,-5,Y-ce-hl)*ss(5,-5,ce-hu-Y)*ss(152,143,abs(X-604.8))*(y<12)
    sh=np.where(Y<ce,.88,1.04)+.10*np.exp(-((Y-ce-26)/12.)**2)*ss(90,30,abs(X-604.8)); lc=A3('#b5513f')*sh[...,None]*(1+.06*ns(P*[1,.2,.2],900))[...,None]; c=c*(1-.86*lm[...,None])+lc*.86*lm[...,None]
    c=mixc(c,'#1a1213',.94*scalp(P)); sa=bake(o,S,'@sac')[...,0]; ao=bake(o,S,'ao',.03,32)[...,:1]; ao=np.where((sa>.02)[...,None],1,ao); c=c*(.70+.30*ao); nos=(z>-47); c=mixc(c,SK*np.array([.30,.12,.09]),.85*ss(.10,.55,-N[...,2])*np.exp(-((ax-6.4)/3.0)**4)*ss(-49,-46,z)*ss(-34,-38,z)*(y<0))
    c=mixc(c,np.where(nos[...,None],SK*np.array([.45,.22,.16]),SK*np.array([.78,.34,.29])),ss(.0,.10,sa)); c=mixc(c,'#4a1712',ss(.12,.34,sa)); c=mixc(c,'#1c0605',ss(.40,.85,sa)); return c,nmap(.5*ns(P,520)+.5*ns(P,230),S,.03)
CR=.30; IMGL=lin(IMG)
e_=SC['EY']; EY_=[np.array(e_[:3]),np.array(e_[3:])]; ER_=float(SC['ER'])
only_(['head']); c,n=headtex(D['head'],SZ); im=toimg('head_c',c); nm=toimg('head_n',n,False); D['head'].data.materials.clear(); D['head'].data.materials.append(texmat('head',im,.52,nm,.12)); save('head_c',im,90); save('head_n',nm,84); im=toimg('eye_c',eyetex(512,'#2b1a11','#74502f',.52)); save('eye_c',im,92); em=texmat('eye',im,.08)
for k in 'RL': D['eye'+k].data.materials.clear(); D['eye'+k].data.materials.append(em)
tick('head')
# ===== vải, da, phụ kiện =====
R7=load('r7.png'); 
def gold(a): r,g,b=a[...,0],a[...,1],a[...,2]; return ss(.16,.30,r-b)*ss(.36,.50,r)
GM=gold(R7)[...,None].repeat(3,2)
only_(['shirt','pants','props','body']); GOC=A3('#bb8332')
def linen(P,c,amt,f=620): # vải lanh: sợi dọc ngang, đốm sợi sáng
    w1=ns(P*[1,1,.05],f*1.3); w2=ns(P*[.05,.05,1],f*1.3,9); w=.5*w1+.5*w2; sl=ss(.42,.75,ns(P*[1,1,.03],f*.8,3))+ss(.42,.75,ns(P*[.03,.03,1],f*.8,4)); return c*(1+amt*w+.12*fbm(P,14,3))[...,None]+c*(.55*np.clip(sl,0,1))[...,None],w
def kinds(kd): K=np.round(kd[...,0]); bad=abs(kd[...,0]-K)>.02; return K,bad
if not os.environ.get('HO'): # HO=1: chỉ làm lại đầu và tóc
    o=D['shirt']; P=bake(o,SZ,'pos'); kd=bake(o,SZ,'@kd'); c=bake(o,SZ,'@col').astype(float); ao=bake(o,SZ,'ao',.08,48)[...,:1]; K,bad=kinds(kd); K=np.where(bad,10,K); u,v=kd[...,1],kd[...,2]; pu=A3('#4c3f58'); cl,w=linen(P,np.ones(P.shape)*pu,.34); m=(K>=10)&(K<=12); c=np.where(m[...,None],cl,c); h=w*.8
    # hoa sen chân tà: đọc nét chỉ vàng trong ảnh cận
    yp=np.full(u.shape,600.); 
    for _ in range(4): L_=np.interp(yp,[385,640],[946,967]); R_=np.interp(yp,[130,572],[1015,1150]); xp=L_+(R_-L_)*np.clip(u,0,1); yp=640-68*(xp-967)/183-np.maximum(v,0)*823
    mt=samp(GM,xp,yp)[...,0]*(K==11)*ss(.012,.016,v)*ss(.36,.33,v)*ss(.055,.075,u)*ss(.955,.93,u)
    xs=52+186*np.clip(u,0,1); ys=np.interp(xs,[45,60,80,130,180,235],[628,600,583,565,561,576])-9-np.maximum(v-.004,0)*1500; mt=np.maximum(mt,samp(GM,xs,ys)[...,0]*(K==12)*ss(.004,.007,v)*ss(.090,.082,v)*(1-(xs>214)*(ys<514)))
    c=mixc(c,GOC*(1+.25*ns(P,900))[...,None],mt*.95); h=h+1.6*mt; m=K==13; c=np.where(m[...,None],A3('#c08a2e')*(1+.22*ns(P,700)+.10*fbm(P,40))[...,None],c); h=np.where(m,ns(P,600),h); c=c*(.50+.50*ao); fin(o,'shirt',c,h,.92,.10)
    o=D['pants']; P=bake(o,SZ,'pos'); kd=bake(o,SZ,'@kd'); c=bake(o,SZ,'@col').astype(float); ao=bake(o,SZ,'ao',.08,48)[...,:1]; K,bad=kinds(kd); cl,w=linen(P,c,.30,520); m=K==15; c=np.where(m[...,None],c*(1+.25*ns(P*[1,1,.3],500)+.2*fbm(P,60))[...,None],cl); h=np.where(m,.8*ns(P,420),w*.9); c=c*(.48+.52*ao)*np.array([1.05,1.,.95]); fin(o,'pants',c,h,.94,.11)
    o=D['body']; S2=SZ//2; P=bake(o,S2,'pos'); ao=bake(o,S2,'ao',.04,48)[...,:1]; c=np.ones(P.shape)*SK*np.array([.98,.95,.92])*(1+.05*fbm(P,30)+.025*ns(P,300))[...,None]; c=mixc(c,SK*np.array([1.02,.68,.58]),.30*ss(.82,.74,P[...,2])*(P[...,2]>.6)); c=c*(.60+.40*ao); fin(o,'body',c,.3*ns(P,230),.55,.06,.1,sz=S2)
    o=D['props']; P=bake(o,SZ,'pos'); kd=bake(o,SZ,'@kd'); c=bake(o,SZ,'@col').astype(float); ao=bake(o,SZ,'ao',.05,48)[...,:1]; K,bad=kinds(kd); u,v=kd[...,1],kd[...,2]; n1=fbm(P,22,4); n2=ns(P,240); cr=abs(ns(P,60,3)); h=np.zeros(K.shape)
    m=(K==0)|(K==19); c=np.where(m[...,None],c*(1+.34*n1+.14*n2)[...,None],c); c=mixc(c,'#9a6038',m*(.42*ss(.25,.75,n1)+.30*ss(.05,.0,cr)*ss(.0,.5,n1))); c=mixc(c,'#24130b',m*.4*ss(.0,-.7,n1)); h+=m*(.8*fbm(P,150,3)-ss(.08,.0,cr))
    fx=246+(u-.5)*245; fy=898+(v-.62)*300; mt=samp(GM,fx,fy)[...,0]*(K==19)*(abs(fx-246)<64)*(abs(fy-898)<50); c=mixc(c,'#a9682c',mt*.9); h-=1.5*mt
    m=K==14; lf=ss(.05,.30,ns(P*[1,.3,1],75,6))*.5+ss(.12,.0,abs(ns(P*[1,.3,1],60,8)))*.6; ye=A3('#c99526'); c=np.where(m[...,None],ye*(1+.16*ns(P,650)+.10*fbm(P,30))[...,None],c); c=mixc(c,A3('#e2b851'),m*lf*.42*ss(1.05,1.0,P[...,2])); h+=m*.7*ns(P,520)
    m=K==3; g=fbm(P,20,4); c=mixc(c,'#c47a3c',m*.45*ss(-.2,.7,g)); c=mixc(c,'#5f3216',m*.4*ss(.2,.8,-g))
    m=K==18; c=np.where(m[...,None],c*(1+.16*fbm(P,60,4)+.10*ns(P*[1,1,.2],300))[...,None],c); h+=m*.5*fbm(P,120)
    m=K==20; c=np.where(m[...,None],c*(1+.3*ns(P*[1,1,.1],900))[...,None],c)
    c=c*(.48+.52*ao); fin(o,'props',c,h,.62,.13)
    r=np.select([(K==0)|(K==19),K==3,K==4],[.58-.12*ss(-.2,.6,n1),.36,.38],.88); mt=(K==4)*.85; im=toimg('props_r',np.stack([r*0+1,r,mt],-1)[::1],False); save('props_r',im,85)
# tóc
H,Wd=512,256; yy,xx=np.mgrid[0:H,0:Wd]; st=ns(np.stack([xx/Wd*26.,yy/H*1.6,xx*0.],-1),1)*.55+ns(np.stack([xx/Wd*64.,yy/H*2.4,xx*0.+5],-1),1)*.45; c=np.ones((H,Wd,3))*A3('#352c2e')*(1+.6*st)[...,None]; c=mixc(c,'#75656a',.42*ss(.15,.9,st)); im=toimg('hair_c',c); save('hair_c',im,88)
n=np.stack([-(np.roll(st,-1,1)-np.roll(st,1,1))*1.0,st*0,st*0+1],-1); n/=np.linalg.norm(n,axis=2)[...,None]; nm=toimg('hair_n',n*.5+.5,False); save('hair_n',nm,86)
cc=np.empty(len(D['hair'].data.vertices)*4,np.float32); D['hair'].data.color_attributes['col'].data.foreach_get('color',cc); tn=cc.reshape(-1,4)[:,0]; tn=tn/np.median(tn); TONE=np.clip(.55+.45*tn,.45,1.2)
hd0=co(D['head']); setco(D['head'],TWf(hd0)); D['head'].update_tag(); bpy.context.view_layer.update()
o=D['hair']; uvl=o.data.uv_layers.new(name='UVMap'); nl=len(o.data.loops); lv=np.empty(nl,np.int32); o.data.loops.foreach_get('vertex_index',lv); kd_=np.empty(len(o.data.vertices)*4,np.float32); o.data.color_attributes['kd'].data.foreach_get('color',kd_); kd_=kd_.reshape(-1,4); uv=np.stack([kd_[lv,2],kd_[lv,1]/.18],1); f=np.arange(nl).reshape(-1,4); wrap=(uv[f][...,0].max(1)-uv[f][...,0].min(1))>.5; uv[f[wrap],0]=np.where(uv[f[wrap],0]<.3,uv[f[wrap],0]+1,uv[f[wrap],0]); uvl.data.foreach_set('uv',uv.astype(np.float32).ravel()); o.data.materials.clear(); o.data.materials.append(texmat('hair',bpy.data.images['hair_c'],.42,nm))
hb=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get()); hd=BVHTree.FromObject(D['head'],bpy.context.evaluated_depsgraph_get()); q=co(o); N=np.empty(len(q)*3,np.float32); o.data.vertex_normals.foreach_get('vector',N); N=N.reshape(-1,3); rnd=np.random.default_rng(1).normal(size=(14,3)); rnd/=np.linalg.norm(rnd,axis=1)[:,None]; AO=np.zeros(len(q))
for i in range(len(q)):
    c0=0
    for d in rnd:
        d=d if d@N[i]>0 else -d; p=Vector(q[i]+N[i]*.0012)
        if hb.ray_cast(p,Vector(d),.04)[0] or hd.ray_cast(p,Vector(d),.04)[0]: c0+=1
    AO[i]=1-c0/14
AO=(.45+.75*AO)*np.where(kd_[:,3]>-1,1,1)*TONE; tick('hair')
# ---- xuất ----
parts=[]; blob=b''
def exp(n,o,W,C=None):
    global blob
    me=o.data; me.calc_loop_triangles(); nl=len(me.loops); lv=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',lv); uv=np.empty(nl*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); q=co(o)
    if o.parent is None: q=q+np.array(o.location)
    HD=n in('head','lid','teeth','eye'); q=TWf(q) if HD else q
    nr=np.empty(len(q)*3,np.float32); me.vertex_normals.foreach_get('vector',nr); nr=nr.reshape(-1,3); nr=nr/TS if HD else nr; nr=nr/np.maximum(np.linalg.norm(nr,axis=1),1e-9)[:,None]; key=np.concatenate([lv[:,None],np.round(uv*16384).astype(np.int64)],1); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); vi=lv[fi]; T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',T); I=inv[T].astype(np.uint32)
    # sắp xếp đỉnh theo thứ tự dùng
    _,fu=np.unique(I,return_index=True); order=I[np.sort(fu)]; mp=np.empty(len(fi),np.int64); mp[order]=np.arange(len(order)); I=mp[I].astype(np.uint32); vi=vi[order]; U=uv[fi][order]; g=lambda a:np.stack([-a[:,0],a[:,2],a[:,1]],1); P_=g(q[vi]).astype(np.float32); N_=np.round(np.clip(g(nr[vi]),-1,1)*127).astype(np.int8); w=W[vi]; ix=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,ix,1); ww/=np.maximum(ww.sum(1),1e-9)[:,None]; ww=np.round(ww*255); ww[:,0]+=255-ww.sum(1); c_=np.clip((C[vi] if C is not None else np.ones(len(vi)))*200,0,255).astype(np.uint8); n_=len(vi)
    mo=[]
    if n in ('head','lid','teeth','strap'):
        for e in MN:
            if n in('head','lid'): v=np.empty(len(q)*3,np.float32); me.attributes['e_'+e].data.foreach_get('vector',v); v=v.reshape(-1,3)*TS; q2=q+v
            else: v=np.zeros((len(q),3),np.float32); v[nUp[0]:nUp[1]]=JW[e]; v[nUp[1]:]=JW[e]*np.array([1,1,.30 if e=='1' else .85]); q2=q+v
            tr=np.array([t.vertices for t in me.loop_triangles]); fn=np.cross(q2[tr[:,1]]-q2[tr[:,0]],q2[tr[:,2]]-q2[tr[:,0]]); n2=np.zeros_like(q2); fn0=np.cross(q[tr[:,1]]-q[tr[:,0]],q[tr[:,2]]-q[tr[:,0]]); n0=np.zeros_like(q2)
            for c__ in range(3): np.add.at(n2,tr[:,c__],fn); np.add.at(n0,tr[:,c__],fn0)
            nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=1),1e-12)[:,None]; mo.append(np.concatenate([g(v[vi]),g((nz(n2)-nz(n0))[vi])],1).astype(np.float32))
    MO=np.stack(mo,1).tobytes() if mo else b''
    b=P_.tobytes()+U.astype(np.float32).tobytes()+np.concatenate([N_,np.zeros((n_,1),np.int8)],1).tobytes()+ix.astype(np.uint8).tobytes()+ww.astype(np.uint8).tobytes()+np.repeat(c_[:,None],4,1).tobytes()+I.tobytes()+MO; parts.append({'n':n,'v':n_,'i':len(I),'o':len(blob),'m':len(mo)}); blob+=b; print('PART',n,n_,len(I)//3)
def teeth():
    zt=(1465-TV)/816; bm=bmesh.new(); ul=bm.loops.layers.uv.new('uv'); n=64; R=9
    def arch(a,r=1.): return np.array([.0275*r*math.sin(a),TY+.030*(1-math.cos(a))*1.55])
    def strip(z0,z1,up): # hàng răng có khe nhẹ
        V=[]
        for i in range(n+1):
            a=(i/n*2-1)*1.12; g_=abs(((i/n*10.)%1)-.5)*2; bump=.0011*(1-g_**6); q=arch(a); nr_=np.array([math.sin(a),-math.cos(a)]); row=[]
            for j in range(R):
                t_=j/(R-1); z=z0+(z1-z0)*t_; e=(.0010*(g_**8) if j==R-1 else 0)*(1 if up else -1); d=bump*(1-.35*t_**3)-(.0022 if j==R-1 else 0); p=q*(1 if up else .95)+nr_*d+(0 if up else np.array([0,.0060])); row.append(bm.verts.new((p[0],p[1],z+e)))
            V.append(row)
        for i in range(n):
            for j in range(R-1):
                f=bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1])); f.smooth=True
                for lp,(uu,vv) in zip(f.loops,((i/n,j/(R-1)),((i+1)/n,j/(R-1)),((i+1)/n,(j+1)/(R-1)),(i/n,(j+1)/(R-1)))): lp[ul].uv=(.02+.96*uu,(.55+.42*vv) if up else (.05+.42*vv))
    strip(zt+.0095,zt-.0036,True); nu=len(bm.verts); strip(zt-.0145,zt-.0085,False); bm.verts.ensure_lookup_table(); nl_=len(bm.verts)
    # lưỡi
    G_=[]; 
    for i in range(17):
        row=[]
        for j in range(17): a=i/16*2-1; t_=j/16; row.append(bm.verts.new((a*.0150*math.sqrt(max(0.,1-(1-min(1,t_*2.2))**2)*.98+.02),TY+.0260+t_*.030,zt-.0138+.0035*(1-a*a)+.004*t_-.0045*(1-min(1,t_*3))**2)))
        G_.append(row)
    for i in range(16):
        for j in range(16):
            f=bm.faces.new((G_[i][j],G_[i+1][j],G_[i+1][j+1],G_[i][j+1])); f.smooth=True
            for lp in f.loops: lp[ul].uv=(.5,.505)
    bm.normal_update(); me=bpy.data.meshes.new('teeth'); bm.to_mesh(me); o=bpy.data.objects.new('teeth',me); SC_.collection.objects.link(o); return o,(nu,nl_)
def eyelids(): # mí mắt mới: vỏ mịn ôm nhãn cầu, khoét khe mắt theo từng biểu cảm
    n=36; ts=np.linspace(0,1,n+1); S_=[-2,-1,0,.02,.06,.12,.2,.3,.42,.56,.72,.86,1.,1.35]; prof=lambda s:np.interp(s,[0,.06,.2,.42,.7,1],[1.045,1.078,1.10,1.10,1.08,1.03]); ek=['0','1','2','3','4','5','b']; allP={k:[] for k in ek}; F=[]; UVv=[]; base=0
    for si,c in enumerate(EY_):
        sg=(-1,1)[si]; ctr=np.array([c[0]*816,1465-c[2]*816])
        for up in (True,False):
            for k in ek:
                cu,cl=lidcurve(0 if k=='b' else int(k),ts)
                if k=='b': cu=cl+(4*ts*(1-ts))[:,None]*np.array([0,.25])
                E=(cu if up else cl).copy(); E[:,0]*=-1 if sg>0 else 1; q=(E-ctr)/816; q[:,1]*=-1; L=np.linalg.norm(q,axis=1); q*=np.minimum(1,.93*ER_/np.maximum(L,1e-9))[:,None]
                ph=np.pi*(1-ts) if sg>0 else np.pi*ts; ph=np.pi-ph; sx=np.cos(np.pi*ts)*(1 if sg>0 else -1); ring=np.stack([sx,np.sin(np.pi*ts)*(1 if up else -1)],1)*ER_*1.0
                for s in S_:
                    if s==-2: # hàng mi / mép ướt
                        w=(.35+.65*np.sin(np.pi*np.clip(1-ts*.9,0,1))**.5*(1-ts)**.6)*np.sin(np.pi*np.clip(ts*.94+.05,0,1))**.4; ln=(.0021 if up else .0005)*w; y=-np.sqrt(np.maximum((1.045*ER_)**2-(q**2).sum(1),1e-9)); p=np.stack([q[:,0]+sg*ln*(1-ts)*.9,y-ln*.9,q[:,1]-(ln*.35 if up else -ln*.3)*(1 if k!='b' else 1)],1)
                    elif s==-1: y=-np.sqrt(np.maximum((.985*ER_)**2-(q**2).sum(1),1e-9)); p=np.stack([q[:,0],y,q[:,1]],1)
                    elif s>1: p=np.stack([ring[:,0]*1.12,ring[:,0]*0+.28*ER_,ring[:,1]*1.12],1)
                    else:
                        z=q+(ring-q)*s; R=ER_*(prof(s)+(.012 if k=='b' and up else 0)); y=-np.sqrt(np.maximum(R*R-(z**2).sum(1),1e-9)); p=np.stack([z[:,0],y,z[:,1]],1)
                    allP[k].append(p+c)
            vv={-2:.03,-1:.10}; m=n+1
            for s in S_:
                vy=vv.get(s,.16+.80*min(1,max(s,0))**.6)
                if up and s>=0:
                    for t_ in ts: lw=2. if .02<t_<.12 else .52-.24*t_; UVv.append((.25,.16+.13*s/lw if s<lw else .29+.67*min(1,(s-lw)/max(1-lw,.05))**.7))
                else: UVv+= [((.25 if up else .75),vy)]*m
            o_=lambda r,i:base+r*m+i
            for i in range(n):
                F.append((o_(2,i),o_(2,i+1),o_(0,i+1),o_(0,i))); F.append((o_(1,i),o_(1,i+1),o_(2,i+1),o_(2,i)))
                for r in range(2,len(S_)-1): F.append((o_(r,i),o_(r,i+1),o_(r+1,i+1),o_(r+1,i)))
            base+=len(S_)*m
    A={k:np.concatenate(v) for k,v in allP.items()}; me=bpy.data.meshes.new('lid'); me.from_pydata(A['0'].tolist(),[],F); me.update()
    bm=bmesh.new(); bm.from_mesh(me)
    for f in bm.faces:
        f.smooth=True; c=f.calc_center_median(); e_=min(EY_,key=lambda q:abs(q[0]-c.x))
        if f.normal.dot(c-Vector(e_))<0: f.normal_flip()
    bm.to_mesh(me); bm.free(); ul=me.uv_layers.new(name='uv')
    for l in me.loops: ul.data[l.index].uv=UVv[l.vertex_index]
    for k in ek[1:]: a_=me.attributes.new('e_'+k,'FLOAT_VECTOR','POINT'); a_.data.foreach_set('vector',(A[k]-A['0']).astype(np.float32).ravel())
    o=bpy.data.objects.new('lid',me); SC_.collection.objects.link(o)
    # bỏ mí cũ trên da mặt
    H=D['head']; bm=bmesh.new(); bm.from_mesh(H.data); wu,wl_=lidcurve(2,ts); wn=lidcurve(0,ts)[1]
    def inop(c): # nằm trong khe mắt lúc mở to nhất
        u=-abs(c.x)*816; v=1465-c.z*816; return wu[0,0]+.3<u<wu[-1,0]-.2 and np.interp(u,wu[:,0],wu[:,1])+.4<v<max(np.interp(u,wl_[:,0],wl_[:,1]),np.interp(u,wn[:,0],wn[:,1]))-.2
    dl=[f for f in bm.faces if any(f.calc_center_median().y<e_[1]+.1*ER_ and ((f.calc_center_median()-Vector(e_)).length<ER_*1.035 or ((f.calc_center_median()-Vector(e_)).length<ER_*1.12 and inop(f.calc_center_median())) or all((v.co-Vector(e_)).length<ER_*1.058 for v in f.verts)) for e_ in EY_)]; print('MIDcut',len(dl)); bmesh.ops.delete(bm,geom=dl,context='FACES_ONLY'); bm.to_mesh(H.data); bm.free(); return o
setco(D['head'],hd0); D['head'].update_tag(); bpy.context.view_layer.update()
hbv=BVHTree.FromObject(D['head'],bpy.context.evaluated_depsgraph_get()); TV=171.4-float(SC['MZ'])/.95*.816; q_=[hbv.ray_cast(Vector((0,-.4,(1465-t)/816)),Vector((0,1,0)),.6)[0].y for t in (TV-7,TV-5,TV+6,TV+8)]; TY=float(np.mean(q_))+.0085; print('MIDty',q_,TY)
SC_=bpy.context.scene; TE,nUp=teeth(); LD=D['lid']
hw=np.zeros(len(BN)); hw[bi['head']]=1; MN=['1','2','3','4','5','b']; JW={}
q_=co(D['head']); jm=(abs(q_[:,0])<.01)&(q_[:,1]<-.070)&(abs(q_[:,2]-(1465-240)/816)<.006); print('MIDjm',jm.sum())
for e in MN: v=np.empty(len(q_)*3,np.float32); D['head'].data.attributes['e_'+e].data.foreach_get('vector',v); d_=v.reshape(-1,3)[jm].mean(0); JW[e]=np.array([0,max(0,-d_[2])*.42,min(0,d_[2])*.78]); print('MIDjaw',e,d_)
for n in ('body','shirt','pants','props','head'): exp(n,D[n],WT[n])
exp('hair',D['hair'],WT['hair'],AO)
for i,k in enumerate('RL'): w_=np.zeros(len(BN)); w_[bi['eye'+k]]=1; exp('eye',D['eye'+k],np.tile(w_,(len(D['eye'+k].data.vertices),1)))
exp('lid',LD,np.tile(hw,(len(LD.data.vertices),1))); exp('teeth',TE,np.tile(hw,(len(TE.data.vertices),1)))
g=lambda p:[-p[0],p[2],p[1]]
def sweat(): # đường lăn của giọt mồ hôi, đo trên nét mặt mệt
    v=np.empty(len(q_)*3,np.float32); D['head'].data.attributes['e_5'].data.foreach_get('vector',v); H=q_+v.reshape(-1,3); D['head'].data.calc_loop_triangles(); b=BVHTree.FromPolygons(H.tolist(),[tuple(t.vertices) for t in D['head'].data.loop_triangles]); out=[]
    for u,v0,ln,r in ((21,133,6,1.1),(29,139,7,1.35),(25,146,4,1.),(-27,138,8,1.2),(12,137,5,.9),(-14,134,4,.85),(40,184,40,1.2),(-41,180,42,1.3),(-36,200,34,1.),(41,212,28,1.),(33,206,34,.95),(-33,222,24,1.1),(-22,238,14,1.),(20,240,13,.95),(-7,203,3,.7)):
        P=[]
        for i in range(8):
            t=i/7; vv=v0+ln*t; uu=u*(1-.10*t*ln/40)+math.sin(t*5+u)*.5; o=Vector((uu/816,0,(1465-vv)/816)); d=Vector((-u*.010,1,0)).normalized(); s=o-d*.3; h_=b.ray_cast(s,d,.6)
            if h_[0] is None: continue
            P.append(g([round(float(x),5) for x in TWf(np.array(h_[0]))])+g([round(x,3) for x in h_[1]]))
        if len(P)>4: out.append({'p':P,'r':r*.0021})
    print('MIDsweat',len(out)); return out
LC=np.median(FP[165:180,120:150].reshape(-1,3),0); LC=SK*np.array([1.,.96,.93]); print('MIDlc',LC)
hd_=json.dumps({'lid':[float(z) for z in LC],'parts':parts,'bones':BN,'joints':{**{n:g([float(t) for t in J[n]]) for n in J},'eyeR':g(TWf(EY_[0]).tolist()),'eyeL':g(TWf(EY_[1]).tolist())},'sweat':sweat(),'morphs':['happy','surprise','angry','worry','tired','blink']}).encode(); hd_+=b' '*(-len(hd_)%4); open('out/lan.bin','wb').write(struct.pack('<I',len(hd_))+hd_+blob); tick('export')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('final.blend'))
