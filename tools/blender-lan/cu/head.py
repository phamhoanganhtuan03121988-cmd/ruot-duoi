# đầu tả thực (GEO-head_animation_realistic) đặt vào đúng vị trí ảnh mẫu; chạy trong a.py -> biến HB (đối tượng đầu), EY, ER
with bpy.data.libraries.load(BUNDLE) as (a_,b_): b_.objects=['GEO-head_animation_realistic','GEO-head_animation_realistic.sclera.R','GEO-head_animation_realistic.sclera.L']
HB,sR,sL=b_.objects
for o in (HB,sR,sL): bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update(); only(HB); m=[k for k in HB.modifiers if k.type=='MULTIRES'][0]; m.levels=1; bpy.ops.object.modifier_apply(modifier=m.name); HB.data.materials.clear()
M=np.array(HB.matrix_world); h=co(HB)@M[:3,:3].T+M[:3,3]; eR,eL=np.array(sR.matrix_world)[:3,3],np.array(sL.matrix_world)[:3,3]; HB.matrix_world=Matrix.Identity(4); mid=(eR+eL)/2; escl=float(np.linalg.norm(np.array(sR.matrix_world)[:3,0]))
for o in (sR,sL): bpy.data.objects.remove(o)
zp=lambda v:(G0-v)/SC; Se=np.array([25.2/SC/((eL-eR)[0]/2),.97,.97]); T0=np.array([0,-.0665,zp(171.4)]); h=(h-mid)*Se+T0; ER=.0190*.97*escl; print('MIDe',escl); EY=[tuple((e-mid)*Se+T0) for e in (eR,eL)]
nh=len(h); eh=np.empty(len(HB.data.edges)*2,np.int64); HB.data.edges.foreach_get('vertices',eh); eh=eh.reshape(-1,2); dh=np.bincount(eh.ravel(),minlength=nh); VV=lambda q:G0-q[:,2]*SC
def lap(P,w,k,ax=(0,1,2)):
    P=P.copy(); ax=list(ax)
    for _ in range(k):
        S1=np.zeros_like(P); np.add.at(S1,eh[:,0],P[eh[:,1]]); np.add.at(S1,eh[:,1],P[eh[:,0]]); P[:,ax]+=((S1/dh[:,None]-P)*w[:,None])[:,ax]
    return P
# mốc trên đường giữa mặt
i=np.nonzero((abs(h[:,0])<.0012)&(h[:,1]<-.04)&(VV(h)>172)&(VV(h)<275))[0]; i=i[np.argsort(VV(h)[i])]; pr=np.stack([VV(h)[i],h[i,1]],1)
if os.environ.get('SHOW'): print('MID',[(round(float(v),1),round(float(y)*1000,1)) for v,y in pr])
exec(open('fit.py',encoding='utf8').read())
setco(HB,h); smooth(HB)
