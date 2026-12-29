# xem thử: màu theo thuộc tính, ghép đầu
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('b.blend')); D=bpy.data.objects
def app(f,ns):
    if not os.path.exists(f): return
    with bpy.data.libraries.load(os.path.abspath(f)) as (a,b): b.objects=[n for n in a.objects if n in ns]
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
app('h.blend',['head','eyeR','eyeL','lid']); app('hair.blend',['hair','scarf'])
bpy.context.view_layer.update(); T=Matrix.Translation((0,-.018,1.50))@Matrix.Diagonal((1.10,1,.95,1))@Matrix.Translation((0,0,-(1465-171.4)/816))
sk=mat('sk',(.62,.36,.24),.5); ey=mat('ey',(.8,.8,.8),.2); va=mat('va',(1,1,1),.75); nt=va.node_tree; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='col'; nt.links.new(at.outputs[0],nt.nodes['Principled BSDF'].inputs[0])
for o in list(D):
    if o.type!='MESH': continue
    if o.name in('head','eyeR','eyeL','lid'): o.matrix_world=T@o.matrix_world
    o.data.materials.clear(); o.data.materials.append(va if o.name in('hair','scarf') else sk if o.name in('head','body') else ey if o.name[:3]=='eye' else va)
gpu(); stage(2.2); bpy.data.worlds['w'].node_tree.nodes['Background'].inputs[1].default_value=.9
W=os.environ.get('W','body')
if W=='body':
    for i,e in enumerate(((0,-8,.86),(-5.6,5.6,.86),(0,8,.86),(5.6,-5.6,.86))): shot(f'v{i}.png',e,(0 if i!=1 else 0,0 if i!=1 else .0,.86),162,(512,1024),16)
else:
    x,y,z=[float(q) for q in W.split(',')]; 
    for i,a in enumerate((0,-.7,-1.57,3.14)): shot(f'v{i}.png',(x+1.7*math.sin(a),y-1.7*math.cos(a),z+.05),(x,y,z),float(os.environ.get('L','120')),(700,700),20)
