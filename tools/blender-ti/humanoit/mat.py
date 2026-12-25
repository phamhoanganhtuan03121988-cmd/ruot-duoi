import numpy as np; from PIL import Image
a=np.asarray(Image.open('hw/tx/3.png').convert('RGB').resize((512,512),1))/255.; n=512; y,x=np.mgrid[:n,:n]; cx,cy=257/500*n,226/500*n; r=np.hypot(x-cx,y-cy)/n
s=lambda e0,e1,v:(lambda t:t*t*(3-2*t))(np.clip((v-e0)/(e1-e0),0,1))
g=a@np.array([.5,.4,.1]); ir=np.stack([g*.98,g*.60,g*.40],-1)*.80; ir=ir*(1-.55*s(.17,.25,r))[...,None]; ir=ir+np.array([.10,.05,.02])*(s(-.05,.18,(cy-y)/n)*(1-s(.2,.25,r)))[...,None]
pu=(1-s(.128,.142,r))[...,None]; ir=ir*(1-pu)+np.array([.012,.010,.012])*pu
sc=np.clip(a*1.0+.0,0,1); sc=sc*.35+np.array([.90,.87,.85])*.65; sc=sc*(1-.25*s(.33,.6,r))[...,None]; k=s(.246,.262,r)[...,None]; o=ir*(1-k)+sc*k
def hl(dx,dy,rr,v):
    global o; q=(1-s(rr*.72,rr,np.hypot(x-cx-dx*n,y-cy-dy*n)/n))[...,None]*v; o=o*(1-q)+q
hl(.055,.105,.046,.96); hl(-.05,-.12,.024,.28)
Image.fromarray((np.clip(o,0,1)*255).astype('uint8')).save('gg/assets/ti/eye_c.jpg',quality=94)
