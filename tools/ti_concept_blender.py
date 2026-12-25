"""Bản dựng thử Tí trong Blender, để duyệt hình dáng trước khi rig."""
import bpy, math
from mathutils import Vector
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def mat(name, color, rough=.8, metal=0):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1)
    m.use_nodes = True; p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    return m
skin = mat('Da ấm', (.49,.245,.14)); shirt = mat('Vải áo ngà', (.66,.57,.42)); pants = mat('Vải quần nâu', (.105,.055,.035))
hair = mat('Tóc đen', (.024,.013,.008)); red = mat('Khăn đỏ', (.43,.025,.022)); leather = mat('Da hành trang', (.17,.071,.027)); edge = mat('Viền da', (.075,.032,.015))
gold = mat('Đồng', (.57,.31,.073), .35, .65); straw = mat('Lá nón', (.7,.51,.26)); straw_dark = mat('Nan nón', (.32,.19,.08)); ivory = mat('Ô khăn sáng', (.9,.72,.51)); sole = mat('Đế dép', (.11,.055,.03)); black = mat('Mắt', (.016,.008,.004), .15); white = mat('Lòng trắng mắt', (.9,.83,.72)); blush = mat('Môi', (.32,.08,.06)); bg = mat('Nền đá', (.135,.17,.13))
checks = mat('Khăn rằn dệt', (.5,.08,.05))
nodes = checks.node_tree.nodes; tex = nodes.new('ShaderNodeTexChecker'); tex.inputs['Color1'].default_value = (.58,.055,.035,1); tex.inputs['Color2'].default_value = (.92,.79,.61,1); tex.inputs['Scale'].default_value = 9
checks.node_tree.links.new(tex.outputs['Color'], nodes.get('Principled BSDF').inputs['Base Color'])
def surface_detail(material, scale, strength, distance):
    nodes=material.node_tree.nodes; links=material.node_tree.links
    noise=nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=scale; noise.inputs['Detail'].default_value=3
    bump=nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=strength; bump.inputs['Distance'].default_value=distance
    links.new(noise.outputs['Fac'],bump.inputs['Height']); links.new(bump.outputs['Normal'],nodes.get('Principled BSDF').inputs['Normal'])
for material,scale,strength,distance in [(shirt,190,.18,.018),(pants,155,.2,.02),(checks,190,.14,.012),(leather,85,.24,.035),(straw,150,.2,.025),(skin,230,.08,.006)]: surface_detail(material,scale,strength,distance)

def assign(o, m): o.data.materials.append(m); return o
def smooth(o):
    if o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
    return o
def uv(name, loc, scale, material, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc); o=bpy.context.object; o.name=name; o.scale=scale; assign(o,material); return smooth(o)
def cube(name, loc, scale, material, bevel=.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod=o.modifiers.new('Bo mềm','BEVEL'); mod.width=bevel; mod.segments=3
        o.modifiers.new('Pháp tuyến','WEIGHTED_NORMAL')
    return assign(o,material)
def link(name, a, b, r1, r2, material, vertices=20):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2, depth=d.length, location=(a+b)/2)
    o=bpy.context.object; o.name=name; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); assign(o,material); return smooth(o)
def torus(name, loc, major, minor, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=8, location=loc, major_radius=major, minor_radius=minor, rotation=rot)
    o=bpy.context.object; o.name=name; return smooth(assign(o,material))
def curve(name, points, radius, material):
    data=bpy.data.curves.new(name,'CURVE'); data.dimensions='3D'; data.resolution_u=16; data.bevel_depth=radius; data.bevel_resolution=3
    s=data.splines.new('BEZIER'); s.bezier_points.add(len(points)-1)
    for p,co in zip(s.bezier_points,points): p.co=co; p.handle_left_type='AUTO'; p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(o); assign(o,material); return o
def garment(name, x, rings, material):
    # Các vòng cắt cho phép tạo phom vải liên tục thay vì chồng các khối cầu.
    count=32; vertices=[]; faces=[]
    for z,rx,ry in rings:
        for i in range(count):
            a=math.tau*i/count; crease=1+.045*math.cos(7*a+z*6)+.012*math.sin(z*44+3*a)
            vertices.append((x+math.cos(a)*rx*crease,math.sin(a)*ry*crease,z))
    for j in range(len(rings)-1):
        for i in range(count):
            a=j*count+i; b=j*count+(i+1)%count; faces.append((a,b,b+count,a+count))
    faces.extend([tuple(reversed(range(count))),tuple((len(rings)-1)*count+i for i in range(count))])
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(vertices,[],faces); mesh.update()
    o=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(o); assign(o,material); smooth(o)
    mod=o.modifiers.new('Làm mềm nếp vải','SUBSURF'); mod.levels=2; return o
def ribbon(name, points, width, material):
    vertices=[]; faces=[]
    for x,y,z in points: vertices.extend([(x-width/2,y,z),(x+width/2,y,z)])
    for i in range(len(points)-1): j=i*2; faces.append((j,j+1,j+3,j+2))
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(vertices,[],faces); mesh.update()
    o=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(o); assign(o,material)
    o.modifiers.new('Độ dày vải','SOLIDIFY').thickness=.008
    o.modifiers.new('Mềm vải','SUBSURF').levels=2
    return o

# Mặt trước nhân vật hướng về -Y. Tỷ lệ hoạt hình, cao khoảng 2m.
garment('Áo vải có vạt', 0, [(1.46,.16,.10),(1.40,.22,.13),(1.27,.20,.145),(1.13,.18,.13),(1.02,.22,.145),(.94,.23,.14),(.93,.23,.14)], shirt)
cube('Nẹp áo',(0,-.15,1.22),(.035,.018,.38),shirt,.009)
for z in [1.12,1.20,1.28,1.36]: uv('Cúc áo',(0,-.167,z),(.009,.005,.009),edge,12,8)
torus('Thắt lưng vải',(0,0,1.04),.175,.025,red)
link('Cổ', (0,-.005,1.43), (0,-.005,1.57), .075,.072,skin)
uv('Đầu', (0,-.008,1.73), (.155,.13,.198), skin,48,32)
uv('Gò má', (0,-.055,1.685), (.134,.080,.118),skin)
uv('Sống mũi', (0,-.137,1.72), (.016,.022,.045),skin)
uv('Chóp mũi', (0,-.157,1.696), (.020,.022,.018),skin)
for s in [-1,1]:
    uv('Tai', (s*.15,0,1.71), (.030,.024,.055),skin)
    uv('Lòng tai', (s*.165,-.020,1.716), (.012,.006,.028),blush,20,12)
    uv('Mắt trắng', (s*.062,-.124,1.765), (.028,.012,.018), white)
    uv('Mống mắt', (s*.061,-.135,1.765), (.012,.007,.014), hair)
    uv('Con ngươi', (s*.061,-.141,1.765), (.006,.004,.009),black)
    uv('Điểm sáng mắt', (s*.057,-.145,1.771), (.003,.002,.003),white,12,8)
    curve('Mí trên',[(s*.035,-.135,1.767),(s*.061,-.14,1.785),(s*.09,-.124,1.766)],.0035,hair)
    curve('Lông mày',[(s*.035,-.126,1.805),(s*.065,-.128,1.816),(s*.103,-.116,1.805)],.006,hair)
    curve('Mí dưới',[(s*.038,-.132,1.757),(s*.062,-.137,1.749),(s*.086,-.124,1.759)],.0018,blush)
curve('Nụ cười',[(-.048,-.15,1.651),(0,-.163,1.64),(.05,-.15,1.651)],.004,blush)
curve('Môi dưới',[(-.028,-.151,1.643),(0,-.162,1.634),(.029,-.151,1.643)],.0025,blush)
uv('Tóc nền', (0,.01,1.83), (.159,.13,.115),hair)
uv('Tóc sau gáy', (0,.075,1.755), (.138,.070,.11),hair)
for s in [-1,1]:
    for i in range(5):
        uv('Lọn tóc mái', (s*(.02+i*.025),-.105,1.812-i*.003), (.035,.03,.065-i*.005),hair,20,12)
    for i in range(4):
        curve('Lọn tóc sau',[(s*(.03+i*.028),.105,1.81),(s*(.04+i*.027),.135,1.76),(s*(.04+i*.024),.115,1.71)],.009,hair)

# Quần rộng và tay chân, đặt tư thế nghỉ để dễ so hình.
for s in [-1,1]:
    garment('Quần thụng', s*.12, [(.98,.10,.11),(.94,.10,.11),(.80,.115,.12),(.65,.12,.13),(.49,.105,.12),(.37,.095,.105),(.31,.075,.085),(.30,.075,.085)],pants)
    link('Cẳng chân',(s*.13,0,.29),(s*.14,-.01,.13),.045,.04,skin)
    uv('Bàn chân',(s*.14,-.07,.09),(.075,.145,.045),skin)
    uv('Đế dép',(s*.14,-.075,.055),(.082,.155,.025),sole)
    for y in [-.08,-.025]: link('Quai dép',(s*.075,y,.105),(s*.205,y,.105),.013,.013,leather,12)
    uv('Vai áo',(s*.235,0,1.35),(.075,.10,.08),shirt)
    link('Tay áo',(s*.24,0,1.35),(s*.34,-.015,1.12),.075,.061,shirt)
    uv('Gấu tay',(s*.34,-.015,1.12),(.065,.067,.032),shirt)
    link('Cẳng tay',(s*.34,-.015,1.10),(s*.365,-.06,.91),.047,.034,skin)
    uv('Lòng bàn tay',(s*.365,-.06,.895),(.037,.026,.040),skin)
    for i in range(4):
        x=s*(.339+i*.017); z=.867-([.0,.008,.006,.0][i])
        link('Ngón tay',(x,-.064,.885),(x+s*.004,-.070,z),.008,.006,skin,12)
        uv('Đầu ngón',(x+s*.004,-.070,z),(.007,.008,.008),skin,12,8)
    link('Ngón cái',(s*.336,-.063,.905),(s*.319,-.081,.878),.012,.008,skin,12)
    for z in [1.01,1.035]: torus('Dây tay',(s*.355,-.04,z),.040,.006,leather)

# Ba lô sau lưng, đường viền, quai và cuộn chiếu.
cube('Ba lô', (0,.20,1.22),(.37,.17,.43),leather,.065)
cube('Nắp ba lô', (0,.292,1.30),(.34,.045,.16),leather,.025)
cube('Túi phụ ba lô', (0,.302,1.12),(.22,.045,.13),leather,.018)
for s in [-1,1]:
    cube('Túi bên', (s*.201,.20,1.16),(.065,.14,.18),leather,.02)
    cube('Nắp túi bên', (s*.202,.20,1.25),(.07,.145,.035),edge,.01)
for z in [1.08,1.16,1.32,1.36]:
    for i in range(-7,8): cube('Mũi chỉ', (i*.018,.329,z),(.009,.004,.003),straw,.001)
for s in [-1,1]:
    cube('Dây túi', (s*.10,.321,1.20),(.023,.012,.25),edge,.005)
    torus('Khoá túi',(s*.10,.333,1.25),.022,.005,gold,(math.pi/2,0,0))
    curve('Quai vai',[(s*.16,-.10,1.41),(s*.19,.03,1.44),(s*.14,.22,1.35)],.017,edge)
link('Chiếu cuộn',(-.2,.21,1.49),(.2,.21,1.49),.068,.068,straw)
for x in [-.14,.14]: torus('Đai chiếu',(x,.21,1.49),.069,.009,edge,(0,math.pi/2,0))
uv('Bầu nước',(.24,.22,1.03),(.075,.065,.095),straw)
uv('Cổ bầu',(.24,.22,1.13),(.032,.03,.045),straw)
link('Nút bầu',(.24,.22,1.16),(.24,.22,1.18),.016,.016,edge)

# Khăn quàng và các ô đan cách điệu.
torus('Khăn cổ',(0,0,1.49),.105,.043,checks)
for i in range(2):
    pts=[(.02+i*.045,.11,1.49),(.07+i*.04,.23,1.45),(.17+i*.04,.39,1.40),(.25+i*.05,.57,1.42-i*.06)]
    ribbon('Đuôi khăn rằn',pts,.09-i*.01,checks)

# Nón lá với các vòng nan và đỉnh.
bpy.ops.mesh.primitive_cone_add(vertices=80, radius1=.34, radius2=.005, depth=.22, location=(0,.01,1.98))
hat=bpy.context.object; hat.name='Nón lá'; assign(hat,straw); smooth(hat)
for i in range(1,10):
    r=.34*i/10; z=2.09-.22*i/10; torus('Vòng nan nón',(0,.01,z+.002),r,.0028,straw_dark)
torus('Vành nón',(0,.01,1.87),.34,.008,straw_dark)
for s in [-1,1]: curve('Quai nón',[(s*.23,-.01,1.88),(s*.17,-.10,1.72),(s*.08,-.12,1.60),(0,-.12,1.58)],.006,red)

# Sân khấu trung tính để xem hình thể và chất liệu.
cube('Bệ đá',(0,0,.0),(4,4,.08),bg,.04)
world=bpy.context.scene.world; world.color=(.15,.15,.15)
def area(name, loc, energy, size, color):
    bpy.ops.object.light_add(type='AREA', location=loc); o=bpy.context.object; o.name=name; o.data.energy=energy; o.data.shape='DISK'; o.data.size=size; o.data.color=color; o.rotation_euler=(Vector((0,0,1.1))-o.location).to_track_quat('-Z','Y').to_euler()
area('Nắng chính', (3,-4,6), 500, 5, (1,.82,.64)); area('Ánh viền',(-3,3,4), 450, 4,(.72,.85,1)); area('Bù mặt',(-3,-4,2.5),220,3,(1,.9,.8))
bpy.ops.object.camera_add(location=(3.3,-5.2,2.65)); camera=bpy.context.object; camera.rotation_euler=(Vector((0,0,1.10))-camera.location).to_track_quat('-Z','Y').to_euler(); camera.data.type='ORTHO'; camera.data.ortho_scale=2.75
scene=bpy.context.scene; scene.camera=camera; scene.render.engine='CYCLES'; scene.cycles.samples=32
scene.render.resolution_x=900; scene.render.resolution_y=1100; scene.render.resolution_percentage=100
scene.cycles.samples=64
scene.render.image_settings.file_format='PNG'; scene.render.filepath=str(ROOT/'assets'/'ti-blender-preview-v3.png')
scene.world.color=(.16,.19,.16)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'assets'/'ti-blender-concept-v3.blend'))
bpy.ops.render.render(write_still=True)
camera.location=(3.3,5.2,2.65); camera.rotation_euler=(Vector((0,0,1.10))-camera.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath=str(ROOT/'assets'/'ti-blender-preview-v3-back.png')
bpy.ops.render.render(write_still=True)
