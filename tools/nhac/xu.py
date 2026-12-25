from PIL import Image, ImageDraw, ImageFont, ImageFilter; import numpy as np, os
F=['C:/Windows/Fonts/msjhbd.ttc']
n=1024; im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); f=ImageFont.truetype(F[0],192); c=n/2
for ch,x,y in (('光',0,-1),('中',0,1),('通',1,0),('寶',-1,0)): d.text((c+x*308,c+y*308),ch,font=f,fill=255,anchor='mm',stroke_width=5,stroke_fill=255)
h=np.asarray(im.filter(ImageFilter.GaussianBlur(4)),float)/255; y,x=np.mgrid[:n,:n]-c+.5; r=np.hypot(x,y)
sm=lambda a,b,v:np.clip((v-a)/(b-a),0,1)
rim=sm(438,452,r); q=np.maximum(abs(x),abs(y)); box=1-sm(196,206,q); h=np.maximum(h,np.maximum(rim,box)); rg=np.random.default_rng(3); no=np.asarray(Image.fromarray((rg.random((64,64))*255).astype('uint8')).resize((n,n),3),float)/255
h=h*.85+no*.12
gy,gx=np.gradient(np.asarray(Image.fromarray((h*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)),float)/255); N=np.stack([-gx*26,gy*26,np.ones_like(gx)],2); N/=np.linalg.norm(N,axis=2)[...,None]
Image.fromarray(((N*.5+.5)*255).astype('uint8')).resize((512,512),1).save(os.path.dirname(os.path.abspath(__file__))+'/../../assets/xu_n.jpg',quality=88)
v=.40+.60*h; pat=np.clip((no-.55)*2,0,1)*(1-h)*.35; C=np.stack([v*(1-pat*.5),v*(.95-pat*.1),v*(.86+pat*.1)],2); Image.fromarray((np.clip(C,0,1)*255).astype('uint8')).resize((512,512),1).save(os.path.dirname(os.path.abspath(__file__))+'/../../assets/xu_c.jpg',quality=88)
