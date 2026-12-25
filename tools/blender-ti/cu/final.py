import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from skin import *; from ref import *; import time,json,struct
T0=time.time(); tick=lambda s: print('T',s,round(time.time()-T0,1),flush=True)
SZ=int(os.environ.get('SZ','2048')); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('a.blend')); D=bpy.data.objects; SC=bpy.context.scene; gpu()
for n in ('shirt','pants','props','hair'):
    with bpy.data.libraries.load(os.path.abspath(n+'.blend')) as (a,b): b.objects=[n]
    SC.collection.objects.link(b.objects[0])
full=D['full']; 
# ---- xương ----
J={'hips':(0,0,.92),'spine':(0,0,1.0),'chest':(0,.005,1.2),'head':(0,.010,1.462)}
for s,k in ((1,'L'),(-1,'R')): J.update({'u'+k:(s*.182,.022,1.368),'f'+k:(s*.322,.020,1.140),'h'+k:(s*.410,.004,.930),'t'+k:(s*.085,.0,.89),'k'+k:(s*.092,.002,.480),'a'+k:(s*.098,.014,.090)})
J.update({k:tuple(body_fn(v)[0]) for k,v in J.items() if len(k)==2})
PAR={'spine':'hips','chest':'spine','head':'chest',**{p+k:q+k if q!='chest' and q!='hips' else q for k in 'LR' for p,q in (('u','chest'),('f','u'),('h','f'),('t','hips'),('k','t'),('a','k'))}}
TAIL={'hips':(0,0,1.0),'spine':(0,.005,1.2),'chest':(0,.010,1.462),'head':(0,0,1.85)}
for s,k in ((1,'L'),(-1,'R')): TAIL.update({'u'+k:J['f'+k],'f'+k:J['h'+k],'h'+k:(s*.43,-.01,.80),'t'+k:J['k'+k],'k'+k:J['a'+k],'a'+k:(s*.13,-.13,.02)})
arm=bpy.data.armatures.new('A'); ao=bpy.data.objects.new('A',arm); SC.collection.objects.link(ao); only(ao); bpy.ops.object.mode_set(mode='EDIT')
for n in J: b=arm.edit_bones.new(n); b.head=J[n]; b.tail=TAIL[n]
for n,p in PAR.items(): arm.edit_bones[n].parent=arm.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT'); full.hide_viewport=False; full.hide_render=False; full.vertex_groups.clear(); bpy.ops.object.select_all(action='DESELECT'); full.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active=ao; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
BN=list(J)+['pack','eyeR','eyeL']; bi={n:i for i,n in enumerate(BN)}; WB=np.zeros((len(full.data.vertices),len(BN))); gi={g.index:bi[g.name] for g in full.vertex_groups if g.name in bi}
for v in full.data.vertices:
    for g in v.groups:
        if g.group in gi: WB[v.index,gi[g.group]]=g.weight
print('NOW',(WB.sum(1)<.01).sum()); WB/=np.maximum(WB.sum(1),1e-9)[:,None]
fp=co(full); full.data.calc_loop_triangles(); TR=np.array([t.vertices for t in full.data.loop_triangles]); bv=BVHTree.FromPolygons(fp.tolist(),TR.tolist()); tick('rig')
def wts(P):
    o=np.zeros((len(P),len(BN)))
    for i,p in enumerate(P):
        r=bv.find_nearest(Vector(p)); t=TR[r[2]]; a,b,c=fp[t]; v0,v1,v2=b-a,c-a,np.array(r[0])-a; d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1; e=d00*d11-d01*d01 or 1; v=np.clip((d11*d20-d01*d21)/e,0,1); w=np.clip((d00*d21-d01*d20)/e,0,1); o[i]=WB[t[0]]*max(0,1-v-w)+WB[t[1]]*v+WB[t[2]]*w
    return o/np.maximum(o.sum(1),1e-9)[:,None]
def sm(o,W,n):
    e=np.empty(len(o.data.edges)*2,np.int64); o.data.edges.foreach_get('vertices',e); e=e.reshape(-1,2); dg=np.bincount(e.ravel(),minlength=len(W))[:,None]+1
    for _ in range(n): S=W.copy(); np.add.at(S,e[:,0],W[e[:,1]]); np.add.at(S,e[:,1],W[e[:,0]]); W=S/dg
    return W
WT={}
for n in ('shirt','pants','body','head'): p=co(D[n]); W=wts(p); W=sm(D[n],W,8 if n in('shirt','pants') else 0); WT[n]=W

pp=co(D['pants']); D['pants'].data.calc_loop_triangles(); PT=np.array([t.vertices for t in D['pants'].data.loop_triangles]); pbv=BVHTree.FromPolygons(pp.tolist(),PT.tolist()); p=co(D['shirt']); W=WT['shirt']; WP=W.copy()
for i in np.nonzero((p[:,2]<1.02)&(abs(p[:,0])<.30))[0]:
    lo_,nn,t,dd=pbv.find_nearest(Vector(p[i])); a_,b_,c_=PT[t]; d=np.linalg.norm(pp[[a_,b_,c_]]-p[i],axis=1); w_=1/(d+1e-4); w_/=w_.sum(); WP[i]=(WT['pants'][[a_,b_,c_]]*w_[:,None]).sum(0); v=p[i]-np.array(lo_); 
    if p[i][2]<.97:
        o_=np.array([p[i][0],p[i][1]*1.2,0]); o_/=np.linalg.norm(o_)+1e-9; s_=float(v@np.array(nn)) if np.array(nn)@o_>0 else dd; p[i]=p[i]+o_*max(0,.013-s_)*float(ss(.97,.94,p[i][2]))
k=(ss(1.02,.97,p[:,2])*(abs(p[:,0])<.30))[:,None]; WT['shirt']=sm(D['shirt'],W*(1-k)+WP*k,3); setco(D['shirt'],p)
def drop(n,f): # bỏ phần khuất dưới lớp áo quần
    o=D[n]; bm=bmesh.new(); bm.from_mesh(o.data); l=bm.verts.layers.int.new('oi'); 
    for v in bm.verts: v[l]=v.index
    bmesh.ops.delete(bm,geom=[x for x in bm.faces if f(x.calc_center_median())],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); ix=[v[l] for v in bm.verts]; bm.to_mesh(o.data); bm.free(); WT[n]=WT[n][ix]
drop('body',lambda c:(.36<c.z and abs(c.x)<.27) or c.z>1.165); drop('pants',lambda c:c.z>.90)
# đầu cứng, cổ mềm
p=co(D['head']); W=WT['head']; h=np.zeros(len(BN)); h[bi['head']]=1; c=np.zeros(len(BN)); c[bi['chest']]=1; k2=ss(1.415,1.472,p[:,2])[:,None]; WT['head']=c*(1-k2)+h*k2; 
o=D['props']; p=co(o); G0={g.index:g.name for g in o.vertex_groups}; W=np.zeros((len(p),len(BN))); fr=[]
for v in o.data.vertices:
    if v.groups and G0[v.groups[0].group]!='belt': W[v.index,bi[{'neck':'chest'}.get(G0[v.groups[0].group],G0[v.groups[0].group])]]=1
    else: fr.append(v.index)
W[fr]=wts(p[fr]); W=np.where((W.sum(1)>0)[:,None],W,0); WT['props']=W; W=np.zeros((len(D['hair'].data.vertices),len(BN))); W[:,bi['head']]=1; WT['hair']=W; tick('wts')
full.hide_render=True; bpy.data.objects.remove(ao)
# ---- UV ----
bm=bmesh.new(); bm.from_mesh(D['body'].data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if not((f.calc_center_median().z<.46) or (abs(f.calc_center_median().x)>.262))],context='FACES') if 0 else None; bm.free()
for n in ('shirt','pants','body','props'): pack(D[n],.004 if n!='props' else .002,True); tick('uv '+n)
IM={}; A3=lambda c:np.array(srgb(c)); 
def weave(P,f=620): return .5*ns(P*[1,1,.07],f)+.5*ns(P*[.07,.07,1],f,9)
def save(nm,im,q=88): im.filepath_raw=os.path.abspath(f'out/{nm}.jpg'); im.file_format='JPEG'; SC.render.image_settings.quality=q; im.save()
os.makedirs('out',exist_ok=True)
def fin(o,n,c,h,rough,k=.10,sss=0,metal=0,sz=SZ):
    if n=='pants': c=c*np.array([1.06,1.16,1.20])
    im=toimg(n+'_c',c); nm=toimg(n+'_n',nmap(h,sz,k),False); o.data.materials.clear(); o.data.materials.append(texmat(n,im,rough,nm,sss,metal)); save(n+'_c',im); save(n+'_n',nm,86); tick(n)
PL=plates(); tick('plates')
exec(open('lmk.py',encoding='utf8').read())
def faceplate(): # ảnh biểu cảm thản nhiên (nét hơn) -> da sạch: bỏ tóc, quai nón, mắt
    a=load('e0.png'); H,W=a.shape[:2]; yy,xx=np.mgrid[0:H,0:W]; X=(xx-150)*3.; Y=(yy-140)*3.; du=X-ZX; L=a@[.3,.59,.11]; r,g=a[...,0],a[...,1]
    hw=np.interp(Y,[20,60,150,330,430,500,560,600,612],[150,195,215,212,200,165,105,45,0]); m=(abs(du)<hw)&(Y>10)
    d=E_[0]; brow=np.zeros(m.shape,bool)
    for k in ('bl','br'):
        p=d[k]; brow|=(abs(Y-np.interp(X,[q[0] for q in p],[q[1] for q in p]))<26)&(X>p[0][0]-12)&(X<p[2][0]+12)
    mouth=(abs(Y-450)<32)&(abs(du)<108); dark=(L<.40)&~brow&~mouth&~((abs(Y-372)<22)&(abs(du)<70)); m&=~grow(dark,3); m&=~grow((r-g>.30)&(g<.42)&~mouth&~brow,3)
    for (ex,ey) in d['ir']: m&=np.hypot((X-ex)/62.,(Y-ey)/33.)>1
    m&=~((Y<150)&~brow&(L<.62)&(Y<np.interp(X,[100,200,300,400,540],[170,150,60,30,60]))); return lin(np.clip(fill(a,m),0,1)),m
FP,FM=faceplate()
def sideplate(): # má, tai, cổ nhìn ngang
    a=load('r3.png'); return a
def headtex(o,S):
    P=bake(o,S,'pos'); N=bake(o,S,'nrm'); u,v=fuv(P); u=u-CF; o_=off(0); X=u/K_+ZX+o_[0]; Y=(v-171.4)/K_+ZY+o_[1]; f=samp(FP,X/3+150,Y/3+140); sk=np.median(FP[225:262,190:215].reshape(-1,3),0); print('MIDsk',sk)
    c=np.ones(P.shape)*sk; c*=(1+.05*fbm(P,45)+.035*ns(P,600))[...,None]; w=ss(.25,.62,-N[...,1])*ss(-.012,-.040,P[...,1])*ss(1.462,1.476,P[...,2])*ss(62,50,abs(u)); c=c*(1-w[...,None])+f*w[...,None]
    # ửng hồng má, mũi, tai; tàn nhang
    rd=lambda q,k: mixc(q,sk*np.array([1.04,.70,.58]),k)
    c=rd(c,.22*G(abs(u)-33,11)*G(v-196,10)*(P[...,1]<-.02)); c=rd(c,.40*ss(.066,.075,abs(P[...,0]))*(P[...,2]>1.5)*(P[...,2]<1.63))
    rg=np.random.default_rng(7); fk=np.zeros(S*S).reshape(S,S)
    for _ in range(46): cx=rg.choice([-1,1])*rg.uniform(16,46); cy=rg.normal(193,8); rr=rg.uniform(.45,.95); fk=np.maximum(fk,rg.uniform(.25,.6)*np.exp(-((u-cx)**2+(v-cy)**2)/rr**2)*(P[...,1]<-.02))
    c=mixc(c,sk*np.array([.70,.48,.38]),fk*.8)
    fr=(N[...,1]<.2)&(P[...,1]<-.03); Ld0=np.load('lid0.npy'); Ld0=(Ld0[0]+Ld0[1]*[-1,1])/2; Ld=[Ld0,Ld0*[-1,1]]; er_=np.min([np.linalg.norm(P-np.array(e),axis=-1) for e in EY_],0)
    nl2=np.zeros(u.shape)
    for k_,l in enumerate(Ld): # viền mi bám đúng mí
        sg=(-1,1)[k_]; q=l*[sg,1]; o0,i0=q[0],q[1]; us=u*sg; T=sorted([tuple(o0),tuple(i0)]+[tuple(z) for z in q[2:5]]); B=sorted([tuple(o0),tuple(i0)]+[tuple(z) for z in q[5:8]]); yt=np.interp(us,[z[0] for z in T],[z[1] for z in T]); yb=np.interp(us,[z[0] for z in B],[z[1] for z in B]); on=ss(i0[0]-1.5,i0[0]+1.5,us)*ss(o0[0]+3.,o0[0]+.5,us)*fr
        nl2=np.maximum(nl2,ss(2.6,1.4,np.maximum(yt-v,v-yb))*(u*sg>0)); pass
    rm=ss(ER_*1.075,ER_*1.045,er_)*0; c=mixc(c,'#1c100b',rm*ss(1.2,-1.2,v-171.2+abs(abs(u)-25)*0)*.95); c=mixc(c,sk*np.array([.70,.40,.34]),rm*ss(-1.2,1.2,v-171.2)*.8)
    q=PV+(P-PV)/HSC; an=np.arctan2(q[...,0],-(q[...,1]+.016)); hl=np.interp(abs(an),[0,.5,.9,1.15,1.35,1.6,1.9,2.3,3.15],[1.735,1.733,1.715,1.670,1.632,1.655,1.628,1.578,1.556]); c=mixc(c,'#15100e',.95*ss(-.004,.010,q[...,2]-hl)*(abs(P[...,0])<.070))
    sa=bake(o,S,'@sac')[...,0]; inm=(sa>.02); ao=bake(o,S,'ao',.03,32)[...,:1]; ao=np.where(inm[...,None],1,ao); c=c*(.86+.14*ao)
    c=mixc(c,sk*np.array([.78,.40,.36]),ss(.0,.08,sa)); c=mixc(c,'#5a1a15',ss(.08,.28,sa)); c=mixc(c,'#1c0605',ss(.35,.8,sa)); return c,nmap(.5*ns(P,520)+.5*ns(P,230),S,.07)
EY_=[np.array(co(D['eye'+k])).mean(0)+(np.array(D['eye'+k].location) if D['eye'+k].parent is None else 0) for k in 'RL']; ER_=float(np.linalg.norm(co(D['eyeR'])-co(D['eyeR']).mean(0),axis=1).max()); print('MIDeye',EY_,ER_)
c,n=headtex(D['head'],SZ); im=toimg('head_c',c); nm=toimg('head_n',n,False); D['head'].data.materials.clear(); D['head'].data.materials.append(texmat('head',im,.52,nm,.12)); save('head_c',im,90); save('head_n',nm,84); im=toimg('eye_c',eyetex()); save('eye_c',im,92); em=texmat('eye',im,.08)
for k in 'RL': D['eye'+k].data.materials.clear(); D['eye'+k].data.materials.append(em)
tick('head')
for n in (() if os.environ.get('HO') else ('shirt','pants')):
    o=D[n]; P=bake(o,SZ,'pos'); N=bake(o,SZ,'nrm'); ao_=bake(o,SZ,'ao',.08,48)[...,:1]; w=weave(P); c=project(P,N,PL[n+'F'],PL[n+'B']); m0=np.median(PL[n+'F'][(slice(505,585),slice(532,582)) if n=='shirt' else (slice(930,1030),slice(350,440))].reshape(-1,3),0); sd=(1-ss(.15,.45,abs(N[...,1])))[...,None]; c=c*(1-.7*sd)+m0*(1+.10*fbm(P,12,3))[...,None]*.7*sd; c*=(1+(.09 if n=='shirt' else .14)*w)[...,None]; 
    if n=='shirt': # nẹp áo + nút
        fr_=(N[...,1]<-.3)&(P[...,1]<-.02); xc=.004; pl=fr_*np.maximum(np.exp(-((P[...,0]-xc-.013)/.0011)**2),.7*np.exp(-((P[...,0]-xc+.013)/.0010)**2)); c*=(1-.38*pl)[...,None]
        for bz in (1.312,1.256,1.196,1.140,1.075): d_=np.hypot(P[...,0]-xc,P[...,2]-bz); c=mixc(c,'#8d6f4c',fr_*ss(.0068,.0058,d_)); c=mixc(c,'#4a3522',fr_*.75*(np.exp(-((d_-.0068)/.0009)**2)+ss(.0014,.0009,np.hypot(abs(P[...,0]-xc)-.0018,P[...,2]-bz))))
    fl=.55 if n=='shirt' else .55+.40*(ss(.36,.42,P[...,2])*ss(.92,.80,P[...,2])*ss(.13,.06,abs(P[...,0])))[...,None]; c=c*(fl+(1-fl)*ao_); fin(o,n,c,w*.8+.4*ns(P,300),.9,.10)
o=D['body']; S2=SZ//2; P=bake(o,S2,'pos'); N=bake(o,S2,'nrm'); ao_=bake(o,S2,'ao',.04,48)[...,:1]; c=project(P,N,PL['skinF'],PL['skinB']); c*=(1+.03*ns(P,300))[...,None]; c=c*(.55+.45*ao_); fin(o,'body',c,.4*ns(P,230),.55,.08,.1,sz=S2)
o=D['props']; P=bake(o,SZ,'pos'); kd=bake(o,SZ,'@kd'); c=bake(o,SZ,'@col').astype(float); ao_=bake(o,SZ,'ao',.05,48)[...,:1]; K=np.round(kd[...,0]); u,v=kd[...,1],kd[...,2]; h=np.zeros(K.shape); tick('props bake')
m=K==0; n1=fbm(P,22,4); n2=ns(P,240); cr=abs(ns(P,60,3)); c=np.where(m[...,None],c*(1+.30*n1+.10*n2)[...,None],c); c=mixc(c,'#a8693a',m*(.42*ss(.25,.75,n1)*ss(.55,.95,ao_[...,0])+.35*ss(.05,.0,cr)*ss(.0,.5,n1))); c=mixc(c,'#24130b',m*.4*ss(.0,-.7,n1)); h+=m*(.8*fbm(P,150,3)-1.0*ss(.08,.0,cr))
m=K==1; c=np.where(m[...,None],c*(1+.22*ns(P,300))[...,None],c); h+=m*.8*ns(P,420)
m=K==2; w=np.sin(u*2*np.pi/.0042)*.5+.5; wv=np.sin(v*2*np.pi/.030+np.floor(u/.0042)*3.14); c=np.where(m[...,None],c*(.72+.30*w+.16*wv+.18*fbm(P,30))[...,None],c); h+=m*(1.2*w+.6*wv)
m=K==3; g=fbm(P,20,4); c=mixc(c,'#e09a4e',m*.45*ss(-.2,.7,g)); c=mixc(c,'#6e3a16',m*.45*ss(.2,.8,-g)); 
m=K==5; per=.027; a1=((u/per)%1)<.5; a2=((v/per)%1)<.5; W1=A3('#eed6c0'); R1=A3('#ad3330'); M1=A3('#cd7a6c'); ck=np.where((a1&a2)[...,None],R1,np.where((a1|a2)[...,None],M1,W1)); wv=np.sin(u*2*np.pi/.0030)*np.sin(v*2*np.pi/.0030); ck=ck*(1+.13*wv+.10*fbm(P,60))[...,None]; c=np.where(m[...,None],ck,c); h+=m*1.0*wv
m=K==6; rq=u; an=v%1; lf=an*36; e=abs(lf-np.floor(lf)-.5)*2; st=ns(np.stack([an*900,rq*14,rq*0],-1),1); lc=ns(np.stack([np.floor(lf),np.floor(rq*3.2+.5*ns(np.stack([np.floor(lf),an*0,an*0],-1),1)),an*0],-1)*1.37,1); rr=abs((rq*13)%1-.5)*2; c=np.where(m[...,None],A3('#efd6a6')*(1+.16*st+.20*lc+.12*fbm(P,16))[...,None],c); c=mixc(c,'#9a7440',m*(.55*ss(.90,.99,e)+.50*ss(.90,.98,rr))); c=np.where((m&(v>1.5))[...,None],c*.82*np.array([1,.90,.76]),c); h+=m*(.7*st-1.4*ss(.9,1,e)-1.0*ss(.88,.98,rr))
ex=.50+.50*ao_; c=c*ex; NN=bake(o,SZ,'nrm')
for sg,raw,uvf in ((-1,'rawF',fuv),(1,'rawB',buv)): # lấy màu thật từ ảnh nếu đúng loại chất liệu
    s_=samp(PL[raw],*uvf(P)); e_=np.where(s_<=.0031308,s_*12.92,1.055*np.maximum(s_,1e-6)**(1/2.4)-.055); L_=e_@np.array([.3,.59,.11]); rb=e_[...,0]-e_[...,2]
    ok=np.select([K==0,K==1,K==2,K==3],[ss(.47,.40,L_)*(P[...,2]>.15),ss(.33,.42,L_)*ss(.18,.24,rb),ss(.28,.36,L_)*ss(.14,.20,rb)*ss(.42,.36,rb),ss(.30,.38,rb)*ss(.34,.42,L_)],0.)
    ok=ok*~((K<2)&(P[...,2]>1.44)&(P[...,1]<.12))*~((K==2)&(P[...,1]>.1)&(sg<0)); w_=(ok*ss(.22,.55,sg*NN[...,1]))[...,None]; c=c*(1-w_)+s_*(.70+.30*ao_)*w_
c=np.where((K==0)[...,None],c*1.22,c)
tri=abs((v%1*3)%1-.5)*2; aa=(tri*2-1)*.95; hq=u*.965; hs=samp(PL['rawB'],509+176*hq*np.sin(aa),20+hq*(138+9*np.cos(aa))); an2=v%1; gr=np.maximum(ss(.93,.985,abs((u*11)%1-.5)*2),ss(1-.10/np.maximum(u,.12)*.5,1-.03/np.maximum(u,.12)*.5,abs((an2*30)%1-.5)*2)); hs=hs*np.array([1.0,.92,.74])*(1-.42*gr*(u<.985))[...,None]*(1+.07*ns(np.stack([np.floor(an2*30),np.floor(u*11),an2*0],-1)*1.37,1)+.10*ns(np.stack([an2*700,u*9,an2*0],-1),1))[...,None]; c=np.where(((K==6)&(v<1.5))[...,None],hs*(.75+.25*ao_),c)
fin(o,'props',c,h,.62,.14)
# mặt nạ độ nhám: kim loại/bầu bóng
r=np.select([K==0,K==3,K==4],[.55-.12*ss(-.2,.6,n1),.34,.38],.88); mt=(K==4)*.85; im=toimg('props_r',np.stack([r*0+1,r,mt],-1)[::1],False); save('props_r',im,85)
# tóc
H,Wd=512,256; yy,xx=np.mgrid[0:H,0:Wd]; st=ns(np.stack([xx/Wd*22.,yy/H*2.2,xx*0.],-1),1)*.6+ns(np.stack([xx/Wd*60.,yy/H*3.,xx*0.+5],-1),1)*.4; c=np.ones((H,Wd,3))*A3('#17110e')*(1+.55*st)[...,None]; c=mixc(c,'#4a3426',.30*ss(.2,.9,st)); im=toimg('hair_c',c); save('hair_c',im,88)
n=np.stack([-(np.roll(st,-1,1)-np.roll(st,1,1))*1.1,st*0,st*0+1],-1); n/=np.linalg.norm(n,axis=2)[...,None]; nm=toimg('hair_n',n*.5+.5,False); save('hair_n',nm,86)
o=D['hair']; uvl=o.data.uv_layers.new(name='UVMap'); nl=len(o.data.loops); lv=np.empty(nl,np.int32); o.data.loops.foreach_get('vertex_index',lv); kd_=np.empty(len(o.data.vertices)*4,np.float32); o.data.color_attributes['kd'].data.foreach_get('color',kd_); kd_=kd_.reshape(-1,4); uv=np.stack([kd_[lv,2],kd_[lv,1]/.18],1); f=np.arange(nl).reshape(-1,4); wrap=(uv[f][...,0].max(1)-uv[f][...,0].min(1))>.5; uv[f[wrap],0]=np.where(uv[f[wrap],0]<.3,uv[f[wrap],0]+1,uv[f[wrap],0]); uvl.data.foreach_set('uv',uv.astype(np.float32).ravel()); o.data.materials.clear(); o.data.materials.append(texmat('hair',bpy.data.images['hair_c'],.42,nm))
hb=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get()); hd=BVHTree.FromObject(D['head'],bpy.context.evaluated_depsgraph_get()); q=co(o); N=np.empty(len(q)*3,np.float32); o.data.vertex_normals.foreach_get('vector',N); N=N.reshape(-1,3); rnd=np.random.default_rng(1).normal(size=(14,3)); rnd/=np.linalg.norm(rnd,axis=1)[:,None]; AO=np.zeros(len(q))
for i in range(len(q)):
    c0=0
    for d in rnd:
        d=d if d@N[i]>0 else -d; p=Vector(q[i]+N[i]*.0012)
        if hb.ray_cast(p,Vector(d),.04)[0] or hd.ray_cast(p,Vector(d),.04)[0]: c0+=1
    AO[i]=1-c0/14
AO=.30+.95*AO; tick('hair')
# ---- xuất ----
parts=[]; blob=b''
def exp(n,o,W,C=None):
    global blob
    me=o.data; me.calc_loop_triangles(); nl=len(me.loops); lv=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',lv); uv=np.empty(nl*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); q=co(o)
    if o.parent is None: q=q+np.array(o.location)
    nr=np.empty(len(q)*3,np.float32); me.vertex_normals.foreach_get('vector',nr); nr=nr.reshape(-1,3); key=np.concatenate([lv[:,None],np.round(uv*16384).astype(np.int64)],1); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); vi=lv[fi]; T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',T); I=inv[T].astype(np.uint32)
    # sắp xếp đỉnh theo thứ tự dùng
    _,fu=np.unique(I,return_index=True); order=I[np.sort(fu)]; mp=np.empty(len(fi),np.int64); mp[order]=np.arange(len(order)); I=mp[I].astype(np.uint32); vi=vi[order]; U=uv[fi][order]; g=lambda a:np.stack([-a[:,0],a[:,2],a[:,1]],1); P_=g(q[vi]).astype(np.float32); N_=np.round(np.clip(g(nr[vi]),-1,1)*127).astype(np.int8); w=W[vi]; ix=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,ix,1); ww/=np.maximum(ww.sum(1),1e-9)[:,None]; ww=np.round(ww*255); ww[:,0]+=255-ww.sum(1); c_=np.clip((C[vi] if C is not None else np.ones(len(vi)))*200,0,255).astype(np.uint8); n_=len(vi)
    mo=[]
    if n in ('head','lid','teeth','strap'):
        for e in MN:
            if n in('head','lid'): v=np.empty(len(q)*3,np.float32); me.attributes['e_'+e].data.foreach_get('vector',v); v=v.reshape(-1,3); q2=q+v
            elif n=='strap': v=(CH[e][None]*ss(1.545,1.49,q[:,2])[:,None]).astype(np.float32); q2=q+v
            else: v=np.zeros((len(q),3),np.float32); v[nUp[0]:nUp[1]]=JW[e]; v[nUp[1]:]=JW[e]*np.array([1,1,.30 if e=='1' else .85]); q2=q+v
            tr=np.array([t.vertices for t in me.loop_triangles]); fn=np.cross(q2[tr[:,1]]-q2[tr[:,0]],q2[tr[:,2]]-q2[tr[:,0]]); n2=np.zeros_like(q2); fn0=np.cross(q[tr[:,1]]-q[tr[:,0]],q[tr[:,2]]-q[tr[:,0]]); n0=np.zeros_like(q2)
            for c__ in range(3): np.add.at(n2,tr[:,c__],fn); np.add.at(n0,tr[:,c__],fn0)
            nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=1),1e-12)[:,None]; mo.append(np.concatenate([g(v[vi]),g((nz(n2)-nz(n0))[vi])],1).astype(np.float32))
    MO=np.stack(mo,1).tobytes() if mo else b''
    b=P_.tobytes()+U.astype(np.float32).tobytes()+np.concatenate([N_,np.zeros((n_,1),np.int8)],1).tobytes()+ix.astype(np.uint8).tobytes()+ww.astype(np.uint8).tobytes()+np.repeat(c_[:,None],4,1).tobytes()+I.tobytes()+MO; parts.append({'n':n,'v':n_,'i':len(I),'o':len(blob),'m':len(mo)}); blob+=b; print('PART',n,n_,len(I)//3)
def teeth():
    zt=(1465-218.9)/816; bm=bmesh.new(); ul=bm.loops.layers.uv.new('uv'); n=64; R=9
    def arch(a,r=1.): return np.array([.0275*r*math.sin(a),-.0850+.030*(1-math.cos(a))*1.55])
    def strip(z0,z1,up): # hàng răng có khe nhẹ
        V=[]
        for i in range(n+1):
            a=(i/n*2-1)*1.12; g_=abs(((i/n*10.)%1)-.5)*2; bump=.0011*(1-g_**6); q=arch(a); nr_=np.array([math.sin(a),-math.cos(a)]); row=[]
            for j in range(R):
                t_=j/(R-1); z=z0+(z1-z0)*t_; e=(.0010*(g_**8) if j==R-1 else 0)*(1 if up else -1); d=bump*(1-.35*t_**3)-(.0022 if j==R-1 else 0); p=q*(1 if up else .95)+nr_*d+(0 if up else np.array([0,-.0015])); row.append(bm.verts.new((p[0],p[1],z+e)))
            V.append(row)
        for i in range(n):
            for j in range(R-1):
                f=bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1])); f.smooth=True
                for lp,(uu,vv) in zip(f.loops,((i/n,j/(R-1)),((i+1)/n,j/(R-1)),((i+1)/n,(j+1)/(R-1)),(i/n,(j+1)/(R-1)))): lp[ul].uv=(.02+.96*uu,(.55+.42*vv) if up else (.05+.42*vv))
    strip(zt+.0095,zt-.0036,True); nu=len(bm.verts); strip(zt-.0190,zt-.0108,False); bm.verts.ensure_lookup_table(); nl_=len(bm.verts)
    # lưỡi
    G_=[]; 
    for i in range(17):
        row=[]
        for j in range(17): a=i/16*2-1; t_=j/16; row.append(bm.verts.new((a*.0150*math.sqrt(max(0.,1-(1-min(1,t_*2.2))**2)*.98+.02),-.0755+t_*.040,zt-.0128+.0035*(1-a*a)+.004*t_-.0045*(1-min(1,t_*3))**2)))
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
            for s in S_: vy=vv.get(s,.16+.80*min(1,max(s,0))**.6); UVv+= [((.25 if up else .75),vy)]*m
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
def chinstrap(): # quai nón ôm dưới cằm
    A=json.load(open('quai.json')); hv=co(D['head']); hbv=BVHTree.FromObject(D['head'],bpy.context.evaluated_depsgraph_get()); K=[A[0],(-.094,-.042,1.543),(-.064,-.056,1.504),(-.038,-.070,1.485),(-.017,-.079,1.479),(0,-.081,1.4775),(.017,-.079,1.479),(.038,-.070,1.485),(.064,-.056,1.504),(.094,-.042,1.543),A[1]]; K=np.array(K,float); P=[]
    for i in range(len(K)-1):
        a,b,c,d=K[max(i-1,0)],K[i],K[i+1],K[min(i+2,len(K)-1)]
        for j in range(8): u=j/8; P.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    P.append(K[-1]); P=np.array(P)
    for _ in range(400): # kéo căng: rút ngắn dây, đẩy ra khỏi da; giữ chỗ dưới cằm
        Q=P.copy(); P[1:-1]=(P[:-2]+P[2:])/2; mid=abs(Q[:,0])<.040; P[mid]=Q[mid]
        for i in range(1,len(P)-1):
            lo,nn,_t,dd=hbv.find_nearest(Vector(P[i])); s=(Vector(P[i])-lo).dot(nn)
            if dd<.03 and s<.0022: P[i]+=np.array(nn)*(.0022-s)
    for _ in range(12): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    for i in range(1,len(P)-1):
        lo,nn,_t,dd=hbv.find_nearest(Vector(P[i])); s=(Vector(P[i])-lo).dot(nn)
        if dd<.03 and s<.0020: P[i]+=np.array(nn)*(.0020-s)
    bm=bmesh.new(); bm.loops.layers.uv.new('uv'); R=[]; T_=np.gradient(P,axis=0)
    for p,tt in zip(P,T_):
        tt=tt/np.linalg.norm(tt); n=np.cross(tt,[0,-1,.2]); n/=np.linalg.norm(n); b=np.cross(tt,n); R.append([bm.verts.new(p+(n*math.cos(a)*.0019+b*math.sin(a)*.0015)) for a in np.arange(8)/8*6.28318])
    for i in range(len(R)-1):
        for j in range(8): f=bm.faces.new((R[i][j],R[i+1][j],R[i+1][(j+1)%8],R[i][(j+1)%8])); f.smooth=True
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('strap'); bm.to_mesh(me); o=bpy.data.objects.new('strap',me); SC_.collection.objects.link(o); return o
SC_=bpy.context.scene; TE,nUp=teeth(); LD=eyelids(); ST=chinstrap()
hw=np.zeros(len(BN)); hw[bi['head']]=1
MN=['1','2','3','4','5','b']; JW={}; CH={}
q_=co(D['head']); s_=np.empty(len(q_)*4,np.float32); D['head'].data.attributes['sac'].data.foreach_get('color',s_); jm=(abs(q_[:,0])<.01)&(q_[:,1]<-.085)&(abs(q_[:,2]-(1465-226)/816)<.004)
for e in MN: v=np.empty(len(q_)*3,np.float32); D['head'].data.attributes['e_'+e].data.foreach_get('vector',v); d_=v.reshape(-1,3)[jm].mean(0); JW[e]=np.array([0,max(0,-d_[2])*.25,min(0,d_[2])*.85]); cm_=(abs(q_[:,0])<.018)&(abs(q_[:,1]+.080)<.014)&(q_[:,2]<1.497)&(q_[:,2]>1.47); d2_=v.reshape(-1,3)[cm_]; CH[e]=np.array([0,0,min(0,d2_[:,2].min())]); print('MIDjaw',e,d_,CH[e])
for n in ('body','shirt','pants','props','head'): exp(n,D[n],WT[n])
exp('hair',D['hair'],WT['hair'],AO)
for k in 'RL': w_=np.zeros(len(BN)); w_[bi['eye'+k]]=1; exp('eye',D['eye'+k],np.tile(w_,(len(D['eye'+k].data.vertices),1)))
exp('lid',LD,np.tile(hw,(len(LD.data.vertices),1)))
exp('strap',ST,np.tile(hw,(len(ST.data.vertices),1)))
exp('teeth',TE,np.tile(hw,(len(TE.data.vertices),1)))
g=lambda p:[-p[0],p[2],p[1]]
def sweat(): # đường lăn của giọt mồ hôi, đo trên nét mặt mệt
    v=np.empty(len(q_)*3,np.float32); D['head'].data.attributes['e_5'].data.foreach_get('vector',v); H=q_+v.reshape(-1,3); D['head'].data.calc_loop_triangles(); b=BVHTree.FromPolygons(H.tolist(),[tuple(t.vertices) for t in D['head'].data.loop_triangles]); out=[]
    for u,v0,ln,r in ((21,133,6,1.1),(29,139,7,1.35),(25,146,4,1.),(-27,138,8,1.2),(12,137,5,.9),(-14,134,4,.85),(40,184,40,1.2),(-41,180,42,1.3),(-36,200,34,1.),(41,212,28,1.),(33,206,34,.95),(-33,222,24,1.1),(-22,238,14,1.),(20,240,13,.95),(-7,203,3,.7)):
        P=[]
        for i in range(8):
            t=i/7; vv=v0+ln*t; uu=u*(1-.10*t*ln/40)+math.sin(t*5+u)*.5; o=Vector((uu/816,0,(1465-vv)/816)); d=Vector((-u*.010,1,0)).normalized(); s=o-d*.3; h_=b.ray_cast(s,d,.6)
            if h_[0] is None: continue
            P.append(g([round(x,5) for x in h_[0]])+g([round(x,3) for x in h_[1]]))
        if len(P)>4: out.append({'p':P,'r':r*.0021})
    print('MIDsweat',len(out)); return out
LC=FP[int(158/3+140)+0:int(176/3+140)+1,int(195/3+150):int(250/3+150)].reshape(-1,3); LC=np.median(FP[225:262,190:215].reshape(-1,3),0)*np.array([.97,.93,.90]); print('MIDlc',LC)
hd_=json.dumps({'lid':[float(z) for z in LC],'parts':parts,'bones':BN,'joints':{**{n:g(J[n]) for n in J},'eyeR':g(EY_[0]),'eyeL':g(EY_[1])},'sweat':sweat(),'morphs':['happy','surprise','angry','worry','tired','blink']}).encode(); hd_+=b' '*(-len(hd_)%4); open('out/ti.bin','wb').write(struct.pack('<I',len(hd_))+hd_+blob); tick('export')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('final.blend'))
