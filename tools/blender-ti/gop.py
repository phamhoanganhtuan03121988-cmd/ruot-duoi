# ghép đầu mới (h.blend) vào a.blend (thân, tay chân giữ nguyên)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('a0.blend')); D=bpy.data.objects; S=bpy.context.scene
for k in ('head','eyeR','eyeL'): D[k].name=k+'_cu'; bpy.data.objects.remove(D[k+'_cu'])
with bpy.data.libraries.load(os.path.abspath('h.blend')) as (a,b): b.objects=['head','lid','eyeR','eyeL']; b.scenes=[a.scenes[0]]
for o in b.objects: S.collection.objects.link(o)
for k in ('EY','ER','MZ'): S[k]=list(b.scenes[0][k]) if k!='ER' else b.scenes[0][k]
bpy.data.scenes.remove(b.scenes[0]); bpy.context.view_layer.update(); D['head'].data.materials.clear(); pack(D['head']); print('MIDgop',[o.name for o in D],list(S['EY']),S['ER']); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('a.blend'))
