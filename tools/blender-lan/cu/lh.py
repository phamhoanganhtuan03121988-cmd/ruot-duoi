import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P')+1])))
from lib import *; from ref import *
fresh(); D=bpy.data.objects
exec(open('head.py',encoding='utf8').read())
head=HB; head.name='head'
for i,e in enumerate(EY):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=ER,location=e); o=bpy.context.object; o.name='eye'+'RL'[i]; smooth(o); q=co(o); uv=o.data.uv_layers[0].data
    for l in o.data.loops: v=q[l.vertex_index]; uv[l.index].uv=(.5+(v[0])/ER*.48,.5+v[2]/ER*.48) if v[1]<0 else (.02,.02)
bm=bmesh.new(); bm.from_mesh(head.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if (lambda c:c.z<(1.418 if c.y<-.02 and abs(c.x)<.035 else 1.426 if c.y<.012 and abs(c.x)<.056 else 1.462))(f.calc_center_median())],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(head.data); bm.free()
bpy.context.scene['EY']=[v for e in EY for v in e]; bpy.context.scene['ER']=ER
print('MIDEY',EY,ER)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('h.blend'))
# xem thử đất sét
gpu(); stage(1.6); bpy.data.worlds['w'].node_tree.nodes['Background'].inputs[1].default_value=1.1; m=mat('sk',(.62,.36,.24),.5); head.data.materials.clear(); head.data.materials.append(m)
AX=np.array([1.10,1.0,.95]); c0=np.array([0,0,(1465-171.4)/816])
for o in (head,D['eyeR'],D['eyeL']): M=Matrix.Diagonal((*AX,1)); o.matrix_world=Matrix.Translation(c0)@M@Matrix.Translation(-c0)@o.matrix_world
for k in 'RL': D['eye'+k].data.materials.append(mat('e'+k,(.8,.8,.8),.2))
z=c0[2]-.02
shot('w0.png',(0,-1.6,z),(0,0,z),150,(700,700),20); shot('w1.png',(1.6,0,z),(0,0,z),150,(700,700),20); shot('w2.png',(1.0,-1.25,z),(0,0,z),150,(700,700),20)
