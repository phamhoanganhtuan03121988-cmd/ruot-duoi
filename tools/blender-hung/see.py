smooth(H); H.data.materials.append(mat('sk',(.55,.5,.47),.45)); em=mat('e',(.8,.8,.8),.2); LO.data.materials.append(mat('l',(.01,.008,.006),.6))
for c in C: bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=R/1000,location=c/1000); o=bpy.context.object; smooth(o); o.data.materials.append(em)
gpu(); stage(1.7); bpy.data.worlds['w'].node_tree.nodes['Background'].inputs[1].default_value=.4; shot('n9.png',(0,-2,0),(0,0,0),50,(16,16),1); c=bpy.data.cameras['c']; c.type='ORTHO'; c.ortho_scale=.19
for k in (0,1,2,3,4,5,'b'):
    v=0 if k==0 else EXP[k]; setco(H,(h+v)/1000); setco(LO,(V_+(0 if k==0 else (v[BT]*BW[:,:,None]).sum(1)))/1000); H.update_tag(); LO.update_tag()
    shot(f's0{k}.png',(0,-2,-.02),(0,0,-.02),50,(480,480),12); a=.72; shot(f's1{k}.png',(2*math.sin(a),-2*math.cos(a)+.03,-.02),(0,.03,-.02),50,(480,480),12)
