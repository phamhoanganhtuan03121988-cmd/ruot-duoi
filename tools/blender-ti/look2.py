import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('final.blend')); gpu(); 
if not bpy.data.objects.get('key'): stage()
VW=[((0,-4.2,1.2),(0,0,.98),66,(620,1000)),((-2.9,-3,1.4),(0,0,.98),66,(620,1000)),((-1.9,3.7,1.9),(0,0,.98),66,(620,1000)),((-.95,-1.5,1.72),(0,0,1.62),66,(860,1000))]
for i,(e,at,l,rs) in enumerate(VW): shot(f'l{i}.png',e,at,l,rs,24)
montage([f'l{i}.png' for i in range(4)],'v.png',4)
