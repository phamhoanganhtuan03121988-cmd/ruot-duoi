"""Bổ sung hành trang và đường may cho bản Tí; gọi add_details(globals()).

Mô-đun chỉ thao tác trong scene Blender hiện tại và không ghi file hay render.
Hình vẽ tham chiếu là định hướng thẩm mỹ, không có nghĩa đây là mẫu đã khớp ảnh.
"""
import math
import bpy


def add_details(api):
    cube, uv, curve = api['cube'], api['uv'], api['curve']
    red, leather, edge = api['red'], api['leather'], api['edge']
    gold, straw, checks = api['gold'], api['straw'], api['checks']

    # Thay dải đỏ nổi tròn bằng dây lưng da, mặt khóa và đuôi dây như concept.
    old = bpy.data.objects.get('Thắt lưng vải')
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    belt = api['torus']('Dây lưng da', (0, 0, 1.045), .18, .016, leather)
    belt.scale.y = .73
    cube('Khóa thắt lưng', (0, -.145, 1.045), (.066, .015, .045), gold, .006)
    cube('Lòng khóa thắt lưng', (0, -.155, 1.045), (.043, .006, .024), edge, .004)
    cube('Đuôi dây thắt lưng', (-.065, -.154, .982), (.028, .013, .125), leather, .006)

    # Nẹp và chỉ may đường viền túi: đặt ở mặt sau túi, không can thiệp rig.
    for s in (-1, 1):
        curve('Gân viền ba lô', [(s*.165,.293,1.36),(s*.176,.295,1.23),
                               (s*.155,.296,1.045),(s*.10,.295,1.012)], .003, edge)
        curve('Quai khâu ba lô', [(s*.115,.312,1.37),(s*.11,.33,1.28),
                                 (s*.10,.33,1.15),(s*.095,.31,1.08)], .009, leather)
        for z in (1.12, 1.17, 1.22, 1.27, 1.32):
            uv('Lỗ quai da', (s*.10,.342,z), (.0025,.0025,.003), edge, 10, 6)
        for z in (1.10,1.20,1.30):
            uv('Đinh tán ba lô', (s*.17,.299,z), (.004,.003,.004), gold, 10, 6)
        # Những sợi gân và sợi buộc quanh cuộn chiếu nhìn rõ từ phía sau.
        for dz in (-.035,0,.035):
            curve('Sợi dệt chiếu', [(s*.19,.19,1.49+dz),(s*.10,.25,1.49+dz),
                                    (0,.26,1.49+dz),(-s*.10,.25,1.49+dz),
                                    (-s*.19,.19,1.49+dz)], .0015, straw)

    # Hai vạt khăn buông phía trước như ảnh chính diện đã duyệt. Mỗi vạt là
    # một tấm vải cong, đủ bề dày, không phải đường ống tròn.
    def scarf_panel(name, x, length, bend):
        rows = 8
        verts = []
        for i in range(rows):
            t = i / (rows - 1)
            y = -.13 - .035*math.sin(math.pi*t) - .016*t
            z = 1.50 - length*t
            offset = bend * t*t
            width = .065 * (1 + .12*t)
            verts.extend(((x+offset-width/2,y,z),(x+offset+width/2,y,z)))
        faces = [(i*2,i*2+1,i*2+3,i*2+2) for i in range(rows-1)]
        mesh = bpy.data.meshes.new(name); mesh.from_pydata(verts, [], faces); mesh.update()
        obj = bpy.data.objects.new(name, mesh); bpy.context.collection.objects.link(obj)
        obj.data.materials.append(checks)
        mod = obj.modifiers.new('Vải có độ dày','SOLIDIFY'); mod.thickness=.005
        mod = obj.modifiers.new('Mềm mép khăn','SUBSURF'); mod.levels=2
        for k in range(6):
            px = x + bend + (k/5-.5)*.058
            curve('Tua khăn',[(px,-.146,1.50-length+.005),
                             (px+(.003 if k%2 else -.003),-.148,1.50-length-.026)],.0015,red)

    scarf_panel('Vạt khăn trước trái', -.044, .29, -.012)
    scarf_panel('Vạt khăn trước phải', .045, .22, .008)

    # Nếp xếp nông tại gấu quần và tay áo, giữ vật liệu và màu cũ.
    for s in (-1, 1):
        for index in range(3):
            z=.33+index*.018
            curve('Nếp gấu quần',[(s*.052,-.038,z),(s*.12,-.075,z-.006),
                                   (s*.19,-.035,z)], .0018, api['pants'])
