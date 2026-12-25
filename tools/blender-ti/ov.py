# đặt mô hình cạnh ảnh mẫu, cùng tỉ lệ (chiếu song song)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *
F=os.environ.get('F','a.blend'); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(F)); gpu(); D=bpy.data.objects
if not D.get('key'): stage()
for n in os.environ.get('ADD','').split():
    with bpy.data.libraries.load(os.path.abspath(n+'.blend')) as (a,b): b.objects=[n]
    o=b.objects[0]; bpy.context.scene.collection.objects.link(o); o.data.materials.clear(); m=mat(n,srgb({'shirt':'#cbb58f','pants':'#5e3f2d'}.get(n,'#ffffff')),.7); o.data.materials.append(m)
    if n in('props','hair'): t=m.node_tree.nodes.new('ShaderNodeAttribute'); t.attribute_name='col'; m.node_tree.links.new(t.outputs[0],[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0].inputs['Base Color'])
if 'full' in D: D['full'].hide_render=True
s=bpy.context.scene; c=bpy.data.cameras.new('o'); c.type='ORTHO'; o=bpy.data.objects.new('o',c); s.collection.objects.link(o); s.camera=o; s.cycles.samples=16; s.cycles.use_denoising=True
def r(p,back,x,z,w,h,res): c.ortho_scale=max(w,h); o.location=(x,4 if back else -4,z); o.rotation_euler=(math.pi/2,0,math.pi if back else 0); s.render.resolution_x,s.render.resolution_y=res; s.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True)
r('o1.png',0,0,712/816-0+ (1465-753-712)/816,1024/816,1506/816,(680,1000)); r('o2.png',1,.0,712/816,1024/816,1506/816,(680,1000)); r('o3.png',0,0,(1465-180)/816,200/816,200/816,(1000,1000))
os.system('ffmpeg -v error -y -i r2.png -i o1.png -i r1.png -i o2.png -filter_complex "[0]crop=1024:1506:0:0,scale=680:1000[a];[2]crop=1024:1506:0:0,scale=680:1000[b];[a][1][b][3]hstack=4" v.png'); os.system('ffmpeg -v error -y -i r2.png -i o3.png -filter_complex "[0]crop=200:200:412:80,scale=1000:1000:flags=lanczos[a];[a][1]hstack=2" vf.png')
