import bpy, bmesh, math, numpy as np, sys, os
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SP=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUNDLE=SP+'/hbm/x/human_base_meshes_bundle.blend'
bpy.context.preferences.view.use_translate_new_dataname=False
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def body(names):
    with bpy.data.libraries.load(BUNDLE,link=False) as (a,b): b.objects=[n for n in a.objects if n in names]
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    return b.objects
def co(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3).astype(np.float64)
def setco(o,a): o.data.vertices.foreach_set('co',a.astype(np.float32).ravel()); o.data.update()
def gpu():
    s=bpy.context.scene; s.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX','CUDA'):
        try: p.compute_device_type=t; p.get_devices(); break
        except Exception as e: print(e)
    for d in p.devices: d.use=d.type!='CPU'
    s.cycles.device='GPU'
def stage(sun=3.2):
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.52,.56,.50,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    for n,e,rot,col,sz in (('key',sun,(50,0,-38),(1,.90,.76),.12),('rim',2.6,(62,0,150),(1,.86,.66),.2)):
        l=bpy.data.lights.new(n,'SUN'); l.energy=e; l.color=col; l.angle=sz; o=bpy.data.objects.new(n,l); o.rotation_euler=[math.radians(a) for a in rot]; s.collection.objects.link(o)
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
def shot(path,eye,at,lens=60,res=(700,860),spp=40):
    s=bpy.context.scene; c=bpy.data.cameras.get('c') or bpy.data.cameras.new('c'); o=bpy.data.objects.get('cam')
    if not o: o=bpy.data.objects.new('cam',c); s.collection.objects.link(o)
    c.lens=lens; o.location=eye; o.rotation_euler=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y').to_euler(); s.camera=o
    s.render.resolution_x,s.render.resolution_y=res; s.cycles.samples=spp; s.cycles.use_denoising=True; s.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True)
def mat(name,col,rough=.6,sss=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.02,.007,.004); b.inputs['Subsurface Scale'].default_value=.4
    return m
def smooth(o): o.data.shade_smooth()
def srgb(h): h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in (0,2,4))
def montage(paths,out,cols): os.system('ffmpeg -v error -y '+' '.join(f'-i "{p}"' for p in paths)+f' -filter_complex "'+(''.join(f'[{i}]' for i in range(len(paths)))+f'hstack={len(paths)}' )+f'" "{out}"')
G=lambda d,s: np.exp(-(d/s)**2)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def only(o):
    bpy.ops.object.select_all(action='DESELECT') if bpy.context.mode=='OBJECT' else None
    o.select_set(True); bpy.context.view_layer.objects.active=o
def boost(o): # thêm chỗ cho mảng chạm nổi
    if o.name!='props': return
    bpy.ops.object.mode_set(mode='OBJECT'); me=o.data; n=len(me.vertices); k=np.empty(n*4,np.float32); me.color_attributes['kd'].data.foreach_get('color',k); k=np.round(k.reshape(-1,4)[:,0]); nl=len(me.loops); lv=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',lv); uv=np.empty(nl*2,np.float32); d=me.uv_layers.active.data; d.foreach_get('uv',uv); uv=uv.reshape(-1,2); kk=k[lv]; f=np.where((kk==23)|(kk==25),2.1,np.where((kk==0)|(kk==4),.7,1.)); d.foreach_set('uv',(uv*f[:,None]).astype(np.float32).ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
def pack(o,margin=.006,smart=False):
    only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    if smart: bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=margin)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); boost(o); bpy.ops.uv.pack_islands(margin=margin,rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
def bake(o,size,kind,ext=.0,spp=1,occ=None):
    """kind: pos | nrm | ao -> mảng numpy H,W,3"""
    if kind=='ao' and size>1024: a=bake(o,size//2,kind,ext,spp); a=a.repeat(2,0).repeat(2,1); return (a+np.roll(a,1,0)+np.roll(a,1,1)+np.roll(np.roll(a,1,0),1,1))/4
    s=bpy.context.scene; im=bpy.data.images.new('bk',size,size,float_buffer=True,alpha=True); im.colorspace_settings.name='Non-Color'; m=bpy.data.materials.new('bk'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.nodes.active=t; nt.links.new(em.outputs[0],out.inputs[0])
    if kind!='ao': a=nt.nodes.new('ShaderNodeAttribute' if kind.startswith('@') else 'ShaderNodeNewGeometry'); a.name='q'; exec("if kind.startswith('@'): a.attribute_name=kind[1:]"); nt.links.new(a.outputs['Color' if kind.startswith('@') else 'Position' if kind=='pos' else 'Normal'],em.inputs[0])
    old=[x for x in o.data.materials]; o.data.materials.clear(); o.data.materials.append(m); only(o); s.cycles.samples=spp; 
    if kind=='ao':
        if not s.world: s.world=bpy.data.worlds.new('w0')
        s.world.light_settings.distance=ext; s.cycles.samples=max(spp,32)
    bpy.ops.object.bake(type='AO' if kind=='ao' else 'EMIT',margin=12,use_clear=True)
    a=np.empty(size*size*4,np.float32); im.pixels.foreach_get(a); o.data.materials.clear(); [o.data.materials.append(x) for x in old]; bpy.data.images.remove(im); bpy.data.materials.remove(m); return a.reshape(size,size,4)[...,:3]
from concurrent.futures import ThreadPoolExecutor
_EX=ThreadPoolExecutor(8)
def _h(i,j,k):
    n=i*np.uint32(374761393)+j*np.uint32(668265263)+k*np.uint32(1274126177); n=(n^(n>>np.uint32(13)))*np.uint32(1103515245); return ((n^(n>>np.uint32(16)))&np.uint32(0xffff)).astype(np.float32)*np.float32(1/65535)
def _ns(q):
    i=np.floor(q); r=(q-i).astype(np.float32); i=i.astype(np.int64).astype(np.uint32); r=r*r*(3-2*r); x,y,z=i[:,0],i[:,1],i[:,2]; a,b,c=r[:,0],r[:,1],r[:,2]; I=np.uint32(1); L=lambda p,q,t:p+(q-p)*t
    return L(L(L(_h(x,y,z),_h(x+I,y,z),a),L(_h(x,y+I,z),_h(x+I,y+I,z),a),b),L(L(_h(x,y,z+I),_h(x+I,y,z+I),a),L(_h(x,y+I,z+I),_h(x+I,y+I,z+I),a),b),c)*2-1
def ns(p,f,off=0): # nhiễu 3D mượt [-1,1]
    q=np.asarray(p,np.float64); sh=q.shape[:-1]; q=q.reshape(-1,3); g=lambda u:_ns(u*f+off+100)
    if len(q)<20000: return g(q).reshape(sh)
    return np.concatenate(list(_EX.map(g,np.array_split(q,max(8,len(q)//65536))))).reshape(sh)
def fbm(p,f,n=4,off=0): return sum(ns(p,f*2**i,off+i*7)*.5**i for i in range(n))/(2-.5**(n-1))
def mixc(c,h,a): c+= (np.array(srgb(h) if isinstance(h,str) else h)-c)*np.asarray(a)[...,None]; return c
def toimg(name,a,srgbout=True): # a tuyến tính
    H,W=a.shape[:2]; im=bpy.data.images.new(name,W,H); a=np.clip(a,0,1); 
    if srgbout: a=np.where(a<=.0031308,a*12.92,1.055*np.power(np.maximum(a,1e-9),1/2.4)-.055)
    else: im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(np.concatenate([a,np.ones((H,W,1))],-1).astype(np.float32).ravel()); im.pack(); return im
def nmap(h,size,k): # độ cao theo texel -> normal map tiếp tuyến
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; m=1/np.sqrt(dx*dx+dy*dy+1); return np.stack([-dx*m,-dy*m,m],-1)*.5+.5
def texmat(name,col,rough=.6,nm=None,sss=0,metal=0,alpha=False):
    m=mat(name,(1,1,1),rough,sss); nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=col; nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Metallic'].default_value=metal
    if nm: u=nt.nodes.new('ShaderNodeTexImage'); u.image=nm; n=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(u.outputs[0],n.inputs['Color']); nt.links.new(n.outputs[0],b.inputs['Normal'])
    return m
