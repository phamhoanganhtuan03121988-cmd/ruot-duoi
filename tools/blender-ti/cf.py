# soi mặt: lưới trơn (trên) và có màu (dưới), 4 góc
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *
F=os.environ.get('F','final.blend'); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(F)); gpu(); s=bpy.context.scene; D=bpy.data.objects
if 'full' in D: D['full'].hide_render=True
if not D.get('key'): stage()
c=bpy.data.cameras.new('o'); o=bpy.data.objects.new('o',c); s.collection.objects.link(o); s.camera=o; c.lens=85; s.cycles.samples=16; s.cycles.use_denoising=True; s.render.resolution_x=s.render.resolution_y=480
def r(n,yaw,el):
    t=Vector((0,-.02,1.565)); a=math.radians(yaw); e=math.radians(el); o.location=t+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*.75; o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=os.path.abspath(n); bpy.ops.render.render(write_still=True)
V=((0,0),(35,0),(90,0),(20,-18)); 
if F=='final.blend':
    for i,(y,e) in enumerate(V): r(f'f{i}.png',y,e)
g=mat('clay',srgb('#c9b8a8'),.7)
for q in D:
    if q.type=='MESH' and q.name in('head','eyeL','eyeR'): q.data.materials.clear(); q.data.materials.append(g)
    elif q.type=='MESH': q.hide_render=True
for i,(y,e) in enumerate(V): r(f'k{i}.png',y,e)
os.system('ffmpeg -v error -y '+' '.join(f'-i k{i}.png' for i in range(4))+' '+' '.join(f'-i f{i}.png' for i in range(4))+' -filter_complex "[0][1][2][3]hstack=4[a];[4][5][6][7]hstack=4[b];[a][b]vstack" vcf.png')
