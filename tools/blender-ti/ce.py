# soi lưới từng biểu cảm
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *
F=os.environ.get('F','a.blend'); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(F)); gpu(); s=bpy.context.scene; D=bpy.data.objects
if not D.get('key'): stage()
for q in D:
    if q.type=='MESH' and q.name not in('head','eyeL','eyeR','teeth'): q.hide_render=True
g=mat('clay',srgb('#c9b8a8'),.7); g2=mat('eb',srgb('#3a2a20'),.3)
for n,m in () if os.environ.get('CLR') else (('head',g),('eyeL',g2),('eyeR',g2)): D[n].data.materials.clear(); D[n].data.materials.append(m)
c=bpy.data.cameras.new('o'); o=bpy.data.objects.new('o',c); s.collection.objects.link(o); s.camera=o; c.lens=85; s.cycles.samples=4; s.cycles.use_denoising=True; s.render.resolution_x=s.render.resolution_y=int(os.environ.get('R','330'))
h=D['head']; q=co(h); k=0; t=Vector((0,-.02,1.55))
for y in (0,40):
    for e in ('',1,2,3,4,5,'b'):
        d=0
        if e!='': d=np.empty(len(q)*3,np.float32); h.data.attributes[f'e_{e}'].data.foreach_get('vector',d); d=d.reshape(-1,3)
        setco(h,q+d); a=math.radians(y); o.location=t+Vector((math.sin(a),-math.cos(a),0))*.6; o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=os.path.abspath(f'q{k}.png'); bpy.ops.render.render(write_still=True); k+=1
os.system('ffmpeg -v error -y '+' '.join(f'-i q{i}.png' for i in range(14))+' -filter_complex "[0][1][2][3][4][5][6]hstack=7[a];[7][8][9][10][11][12][13]hstack=7[b];[a][b]vstack" ve.png')
