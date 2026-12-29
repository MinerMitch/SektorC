
import bpy, bmesh, json, numpy as np
from mathutils import Vector
d = json.load(open(r"D:\SektorC\Scripts\ge130\roadverts.json"))
def load(k):
    o=d[k]; return np.array(o["V"],float), np.array(o["T"],int), np.array(o["M"],int)
RV,RT,RM = load("GE118_LeipzigerStr_Asphalt_Ribbon")
CV,CT,CM = load("CRO_NWO_Roads_Overlay")
# cutter from asphalt + curb triangles (mat 0,1) -> closed prism
sel = [ti for ti in range(len(RT)) if RM[ti] in (0,1)]
bm = bmesh.new()
vmap={}
def gv(i, dz):
    key=(i,dz)
    if key not in vmap:
        v=RV[i]; vmap[key]=bm.verts.new((v[0],v[1],v[2]+dz))
    return vmap[key]
TOP=3000.0; BOT=-3000.0
for ti in sel:
    a,b,c = RT[ti]
    bm.faces.new((gv(a,TOP), gv(b,TOP), gv(c,TOP)))
    bm.faces.new((gv(c,BOT), gv(b,BOT), gv(a,BOT)))
bm.verts.ensure_lookup_table()
# boundary edges of top
from collections import Counter
ec=Counter()
for ti in sel:
    t=RT[ti]
    for k in range(3):
        e=tuple(sorted((int(t[k]), int(t[(k+1)%3]))))
        ec[e]+=1
nb=0
for (a,b),n in ec.items():
    if n==1:
        bm.faces.new((gv(a,TOP), gv(a,BOT), gv(b,BOT), gv(b,TOP))); nb+=1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
print("cutter faces", len(bm.faces), "boundary", nb)
me = bpy.data.meshes.new("cutter"); bm.to_mesh(me); bm.free()
cut = bpy.data.objects.new("cutter", me); bpy.context.collection.objects.link(cut)
# CRO
bm = bmesh.new()
vs=[bm.verts.new(tuple(v)) for v in CV]
bm.verts.ensure_lookup_table()
for ti in range(len(CT)):
    try:
        f=bm.faces.new([vs[int(i)] for i in CT[ti]])
        f.material_index=int(CM[ti])
    except ValueError:
        pass
me2=bpy.data.meshes.new("cro"); bm.to_mesh(me2); bm.free()
cro=bpy.data.objects.new("cro", me2); bpy.context.collection.objects.link(cro)
print("cro faces", len(me2.polygons))
mod = cro.modifiers.new("b", "BOOLEAN")
mod.operation="DIFFERENCE"; mod.object=cut; mod.solver="EXACT"
dg = bpy.context.evaluated_depsgraph_get()
ev = cro.evaluated_get(dg)
res = ev.to_mesh()
print("result faces", len(res.polygons), "verts", len(res.vertices))
V=[tuple(v.co) for v in res.vertices]
T=[]; M=[]
for p in res.polygons:
    vi=list(p.vertices)
    for k in range(1,len(vi)-1):
        T.append((vi[0],vi[k],vi[k+1])); M.append(p.material_index)
np.savez(r"D:\SektorC\Scripts\ge130\cro_bool.npz", V=np.array(V), T=np.array(T), M=np.array(M))
print("saved", len(T))
