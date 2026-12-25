"""Import existing sculpted Tí head mesh and hair into the Blender concept.

The geometry comes from the game, not from the reference image. No facial
rig or texture bake is included. Call build_face with the five materials.
"""
import bpy
import json
from pathlib import Path


def build_face(skin, hair, white, black, lip):
    root = Path(__file__).resolve().parent.parent
    with (root / 'tools' / 'tun-surfaces.json').open(encoding='utf-8') as f:
        parts = {p['name']: p for p in json.load(f)}
    factor = 1.38

    def position(x, y, z):
        # Three.js Y-up, front -Z -> Blender Z-up, front -Y.
        return (x * factor, z * factor, 1.52 + (y - 1.52) * factor)

    def mesh_part(key, name, material):
        p = parts[key]; v = p['positions']; ix = p['indices']
        vertices = [position(*v[i:i+3]) for i in range(0, len(v), 3)]
        # Axis swap changes handedness; reverse winding.
        faces = [(ix[i], ix[i+2], ix[i+1]) for i in range(0, len(ix), 3)]
        mesh = bpy.data.meshes.new(name); mesh.from_pydata(vertices, [], faces); mesh.update()
        obj = bpy.data.objects.new(name, mesh); bpy.context.collection.objects.link(obj)
        obj.data.materials.append(material)
        for poly in mesh.polygons: poly.use_smooth = True
        return obj

    def ellipsoid(name, p, scale, material):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=p)
        obj = bpy.context.object; obj.name = name; obj.scale = scale
        obj.data.materials.append(material)
        for poly in obj.data.polygons: poly.use_smooth = True
        return obj

    def line(name, points, radius, material):
        data = bpy.data.curves.new(name, 'CURVE'); data.dimensions = '3D'
        data.resolution_u = 16; data.bevel_depth = radius; data.bevel_resolution = 3
        spline = data.splines.new('BEZIER'); spline.bezier_points.add(len(points)-1)
        for point, coords in zip(spline.bezier_points, points):
            point.co = coords; point.handle_left_type = 'AUTO'; point.handle_right_type = 'AUTO'
        obj = bpy.data.objects.new(name, data); bpy.context.collection.objects.link(obj)
        obj.data.materials.append(material); return obj

    mesh_part('tun:7', 'Tí - đầu điêu khắc', skin)
    mesh_part('tun:8', 'Tí - tóc điêu khắc', hair)
    for s in (-1, 1):
        x = s * .032 * factor; z = 1.52 + (.1665 * factor); y = -.0672 * factor
        ellipsoid('Mắt', (x, y, z), (.0142*factor, .0142*factor, .0142*factor), white)
        ellipsoid('Mống mắt', (x, y-.0135*factor, z), (.0067*factor, .003*factor, .0073*factor), hair)
        ellipsoid('Đồng tử', (x, y-.016*factor, z), (.0034*factor, .002*factor, .0042*factor), black)
        ellipsoid('Sáng mắt', (x-.002*factor, y-.0178*factor, z+.003*factor), (.0016*factor, .001*factor, .0016*factor), white)
        # Brow follows the sculpted brow ridge; skin geometry forms lids.
        line('Lông mày', [(s*.018,-.119,1.784),(s*.041,-.116,1.796),(s*.069,-.103,1.789)], .0032, hair)
    line('Đường môi', [(-.028,-.129,1.654),(0,-.138,1.650),(.028,-.129,1.654)], .0018, lip)
    return True
