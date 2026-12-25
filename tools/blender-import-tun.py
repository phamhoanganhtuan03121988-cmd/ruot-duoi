"""Nhập bề mặt tĩnh của Tí; bản gốc vẫn nằm trong game."""
import bpy
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
with (root / 'tools' / 'tun-surfaces.json').open(encoding='utf-8') as file:
    parts = json.load(file)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
material = bpy.data.materials.new('Màu đỉnh gốc')
material.diffuse_color = (0.6, 0.4, 0.25, 1)
material.use_nodes = True
nodes = material.node_tree.nodes
color = nodes.new('ShaderNodeVertexColor')
color.layer_name = 'Color'
material.node_tree.links.new(color.outputs['Color'], nodes.get('Principled BSDF').inputs['Base Color'])

for part in parts:
    p, c, ix = part['positions'], part['colors'], part['indices']
    # Three.js Y-up -> Blender Z-up; giữ cùng tay hệ trục.
    vertices = [(p[i], -p[i + 2], p[i + 1]) for i in range(0, len(p), 3)]
    faces = [tuple(ix[i:i + 3]) for i in range(0, len(ix), 3)]
    mesh = bpy.data.meshes.new(part['name'])
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    attribute = mesh.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='POINT')
    for i, item in enumerate(attribute.data):
        item.color = (c[3 * i], c[3 * i + 1], c[3 * i + 2], 1)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    obj = bpy.data.objects.new(part['name'], mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)

bpy.ops.wm.save_as_mainfile(filepath=str(root / 'assets' / 'ti-blender-work-in-progress.blend'))
print('Đã tạo bản Blender: hình học tĩnh, chưa gồm phụ kiện, rig hoặc texture game.')
