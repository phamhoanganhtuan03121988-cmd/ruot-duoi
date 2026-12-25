import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from skin import *
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('a.blend')); gpu(); s=bpy.context.scene; D=bpy.data.objects; h=D['head']
import time; T0=time.time(); SZ=int(os.environ.get('SZ','1024')); c,n=paint_head(h,SZ,'#d49f78','#17100c',s['HS'],None); h.data.materials.clear(); h.data.materials.append(texmat('head',toimg('head_c',c),.52,toimg('head_n',n,False),.12)); em=texmat('eye',toimg('eye_c',eyetex()),.08)
for k in 'RL': D['eye'+k].data.materials.clear(); D['eye'+k].data.materials.append(em)
D['body'].data.materials.clear(); D['body'].data.materials.append(mat('sk',srgb('#d49f78'),.55,.12))
print('PAINT',time.time()-T0); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('a2.blend'))
shot('f0.png',(0,-1.7,1.66),(0,0,1.64),85,spp=32); shot('f1.png',(-.95,-1.35,1.70),(0,0,1.64),85,spp=32); shot('f2.png',(-1.7,0,1.66),(0,0,1.64),85,spp=32); montage(['f0.png','f1.png','f2.png'],'v.png',3)
