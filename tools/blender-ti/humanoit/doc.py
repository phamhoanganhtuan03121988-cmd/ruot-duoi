import json,struct,numpy as np,time
d=open('hw/x_game.glb','rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); B=memoryview(d)[28+n:]
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=j['accessors'][i]; dt=np.dtype(CT[a['componentType']]); c=NC[a['type']]; out=np.zeros((a['count'],c),dt)
    if 'bufferView' in a:
        b=j['bufferViews'][a['bufferView']]; o=b.get('byteOffset',0)+a.get('byteOffset',0); st=b.get('byteStride',dt.itemsize*c)
        raw=np.lib.stride_tricks.as_strided(np.frombuffer(B,np.uint8,offset=o,count=st*(a['count']-1)+dt.itemsize*c),(a['count'],dt.itemsize*c),(st,1)); out=np.ascontiguousarray(raw).view(dt).reshape(-1,c).copy()
    if 'sparse' in a:
        s=a['sparse']; bi=j['bufferViews'][s['indices']['bufferView']]; bv=j['bufferViews'][s['values']['bufferView']]; it=np.dtype(CT[s['indices']['componentType']])
        ix=np.frombuffer(B,it,s['count'],bi.get('byteOffset',0)+s['indices'].get('byteOffset',0)); v=np.frombuffer(B,dt,s['count']*c,bv.get('byteOffset',0)+s['values'].get('byteOffset',0)).reshape(-1,c); out[ix]=v
    if a.get('normalized'): out=out.astype(np.float32)/np.iinfo(dt).max
    return out
bl=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1).astype(np.float32)
names=['body','eyeR','eyeL','brow','lash','teeth']; out={}
nodes=j['nodes']; sk=j['skins'][0]
for x in nodes:
    if 'mesh' not in x: continue
    nm=dict(zip(['Fitted body','Right eye','Left eye','Individual brow hairs','Articulated lashes','Teeth'],names))[x['name']]; m=j['meshes'][x['mesh']]; p=m['primitives'][0]; at=p['attributes']
    js=[nodes[k]['name'].replace('mixamorig','') for k in j['skins'][x['skin']]['joints']]
    out[nm+'_p']=bl(acc(at['POSITION'])); out[nm+'_n']=bl(acc(at['NORMAL'])); out[nm+'_uv']=acc(at['TEXCOORD_0']); out[nm+'_i']=acc(p['indices']).ravel().astype(np.int32); out[nm+'_j']=acc(at['JOINTS_0']); out[nm+'_w']=acc(at['WEIGHTS_0']); out[nm+'_js']=np.array(js)
    if 'COLOR_0' in at: out[nm+'_c']=acc(at['COLOR_0'])
    out[nm+'_m']=np.stack([bl(acc(t['POSITION'])) for t in p['targets']]); mn=(m.get('extras')or{}).get('targetNames')
out['mn']=np.array(mn); np.savez('hw/raw.npz',**out)
for n_ in names:
    p=out[n_+'_p']; print(n_,p.shape,p.min(0),p.max(0),'uv',out[n_+'_uv'].min(0),out[n_+'_uv'].max(0),out[n_+'_c'].dtype if n_+'_c' in out else '')
