# đầu nữ tả thực -> h (toạ độ thế giới, mm quanh tâm hai mắt), nhãn cầu
from lib import *
def fem_src(level=1):
    H,sR,sL=body(['GEO-body_female_realistic','GEO-body_female_realistic.eye.R','GEO-body_female_realistic.eye.L']) if 0 else [None]*3
    os_=body(['GEO-body_female_realistic','GEO-body_female_realistic.eye.R','GEO-body_female_realistic.eye.L']); H=[o for o in os_ if '.eye' not in o.name][0]; eyes=sorted([o for o in os_ if '.eye' in o.name],key=lambda o:o.name[-1]!='R')
    bpy.context.view_layer.update(); only(H); m=[k for k in H.modifiers if k.type=='MULTIRES'][0]; m.levels=level; bpy.ops.object.modifier_apply(modifier=m.name); H.data.materials.clear(); M=np.array(H.matrix_world); h=co(H)@M[:3,:3].T+M[:3,3]; E=[np.array(o.matrix_world)[:3,3] for o in eyes]; R=max(eyes[0].dimensions)/2; H.matrix_world=Matrix.Identity(4); mid=sum(E)/2; h-=mid; E=[e-mid for e in E]
    for o in eyes: bpy.data.objects.remove(o)
    bm=bmesh.new(); setco(H,h); bm.from_mesh(H.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.24 or abs(v.co.x)>.12],context='VERTS')
    # giữ mảnh liền với đầu
    bm.verts.ensure_lookup_table(); top=max(bm.verts,key=lambda v:v.co.z); st=[top]; seen={top}
    while st:
        v=st.pop()
        for e in v.link_edges:
            w=e.other_vert(v)
            if w not in seen: seen.add(w); st.append(w)
    print('MIDparts',len(bm.verts),len(seen)); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in seen],context='VERTS'); bm.to_mesh(H.data); bm.free(); return H,co(H),E,R
