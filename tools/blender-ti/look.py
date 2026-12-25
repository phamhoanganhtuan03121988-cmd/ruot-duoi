import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('a2.blend')); gpu(); D=bpy.data.objects
for n,h in (('shirt','#cbb58f'),('pants','#54362a'),('props',''),('hair','')):
    if not os.path.exists(n+'.blend'): continue
    with bpy.data.libraries.load(os.path.abspath(n+'.blend')) as (a,b): b.objects=[n]
    o=b.objects[0]; bpy.context.scene.collection.objects.link(o); m=mat(n,srgb(h) if h else (1,1,1),.8 if h else .55); o.data.materials.clear(); o.data.materials.append(m)
    if not h: t=m.node_tree.nodes.new('ShaderNodeAttribute'); t.attribute_name='col'; m.node_tree.links.new(t.outputs[0],[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0].inputs['Base Color'])
if 'full' in D: D['full'].hide_render=True
VW=[((0,-4.2,1.2),(0,0,.98),66,(620,1000)),((-2.9,-3,1.4),(0,0,.98),66,(620,1000)),((-1.9,3.7,1.9),(0,0,.98),66,(620,1000)),((2.2,-1.2,1.75) if 0 else (-.95,-1.5,1.72),(0,0,1.62),66,(860,1000))]
for i,(e,at,l,rs) in enumerate(VW): shot(f'l{i}.png',e,at,l,rs,24)
montage([f'l{i}.png' for i in range(4)],'v.png',4)
