
import bpy, bmesh, numpy as np
from collections import Counter
z = np.load(r"D:\SektorC\Scripts\ge130\roadverts.npz")
RV,RT,RM = z["GE118_LeipzigerStr_Asphalt_Ribbon_V"], z["GE118_LeipzigerStr_Asphalt_Ribbon_T"], z["GE118_LeipzigerStr_Asphalt_Ribbon_M"]
CV,CT,CM = z["CRO_NWO_Roads_Overlay_V"], z["CRO_NWO_Roads_Overlay_T"], z["CRO_NWO_Roads_Overlay_M"]
# subset CRO near ribbon bbox
x0,x1=RV[:,0].min()-2000, RV[:,0].max()+2000
y0,y1=RV[:,1].min()-2000, RV[:,1].max()+2000
cen=CV[CT].mean(1)
near = (cen[:,0]>x0)&(cen[:,0]<x1)&(cen[:,1]>y0)&(cen[:,1]<y1)
print("near tris", near.sum())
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
print("cutter faces", len(bm.faces), "boundary", nb, "nonmanifold", sum(1 for e in bm.edges if not e.is_manifold))
me = bpy.data.meshes.new("cutter"); bm.to_mesh(me); bm.free()
cut = bpy.data.objects.new("cutter", me); bpy.context.collection.objects.link(cut)
idx=np.where(near)[0]
bm = bmesh.new()
vmap2={}
for ti in idx:
    vs=[]
    for i in CT[ti]:
        i=int(i)
        if i not in vmap2: vmap2[i]=bm.verts.new(tuple(CV[i]))
        vs.append(vmap2[i])
    try:
        f=bm.faces.new(vs); f.material_index=int(CM[ti])
    except ValueError: pass
me2=bpy.data.meshes.new("cro"); bm.to_mesh(me2); bm.free()
cro=bpy.data.objects.new("cro", me2); bpy.context.collection.objects.link(cro)
print("subset faces", len(me2.polygons))
for solver in ["EXACT","FLOAT","MANIFOLD"]:
    try:
        mod = cro.modifiers.new("b", "BOOLEAN")
        mod.operation="DIFFERENCE"; mod.object=cut; mod.solver=solver
        dg = bpy.context.evaluated_depsgraph_get()
        ev = cro.evaluated_get(dg)
        res = ev.to_mesh()
        print(solver, "result faces", len(res.polygons))
        V=[tuple(v.co) for v in res.vertices]
        T=[]; M=[]
        for p in res.polygons:
            vi=list(p.vertices)
            for k in range(1,len(vi)-1):
                T.append((vi[0],vi[k],vi[k+1])); M.append(p.material_index)
        np.savez(r"D:\SektorC\Scripts\ge130\cro_bool_sub.npz", V=np.array(V), T=np.array(T), M=np.array(M), idx=idx)
        cro.modifiers.remove(mod)
        break
    except Exception as ex:
        print(solver, "err", ex)
