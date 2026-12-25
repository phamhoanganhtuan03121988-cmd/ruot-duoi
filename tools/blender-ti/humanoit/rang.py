import numpy as np; from PIL import Image
f='gg/assets/ti/teeth_c.jpg'; a=np.asarray(Image.open(f).convert('RGB'))/255.; r,g,b=a[...,0],a[...,1],a[...,2]; k=np.clip((g/np.maximum(r,.01)-.68)/.12,0,1)[...,None]*np.clip((r-.35)/.2,0,1)[...,None]
y=a.max(2,keepdims=True)**.8; a=a*(1-k)+np.clip(y*np.array([1,.975,.94]),0,1)*k; Image.fromarray((a*255).astype('uint8')).save(f,quality=92)
