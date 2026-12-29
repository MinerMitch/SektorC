
import bpy, bmesh, numpy as np
from collections import Counter
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"D:\SektorC\Scripts\ge130\cro_src.fbx")
cro=[o for o in bpy.context.scene.objects if o.type=="MESH"][0]
cro.matrix_world.identity()
me=cro.data
print("uv layers", [(u.name, len(u.data)) for u in me.uv_layers], "colors", [c.name for c in me.color_attributes])
co=np.array([v.co[:] for v in me.vertices])
W=co.copy(); W[:,1]*=-1; W[:,2]+=24.0
z=np.load(r"D:\SektorC\Scripts\ge130\roadverts.npz")
RV,RT,RM = z["GE118_LeipzigerStr_Asphalt_Ribbon_V"], z["GE118_LeipzigerStr_Asphalt_Ribbon_T"], z["GE118_LeipzigerStr_Asphalt_Ribbon_M"]
# subset polygons near ribbon bbox
x0,x1=RV[:,0].min()-2000, RV[:,0].max()+2000
y0,y1=RV[:,1].min()-2000, RV[:,1].max()+2000
polys=me.polygons
pv=np.array([p.vertices[0] for p in polys])
# centroid via loop
cen=np.zeros((len(polys),3))
for i,p in enumerate(polys):
    cen[i]=W[list(p.vertices)].mean(0)
near=(cen[:,0]>x0)&(cen[:,0]<x1)&(cen[:,1]>y0)&(cen[:,1]<y1)
print("near", near.sum())
# build subset object and rest object by deleting
def make_obj(name, keep_mask):
    bm=bmesh.new(); bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    dele=[f for f in bm.faces if not keep_mask[f.index]]
    bmesh.ops.delete(bm, geom=dele, context="FACES")
    m=bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    for mat in me.materials: m.materials.append(mat)
    o=bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o)
    return o
sub=make_obj("sub", near)
rest=make_obj("rest", ~near)
print("sub", len(sub.data.polygons), "rest", len(rest.data.polygons))
# cutter in FBX local space
sel=[ti for ti in range(len(RT)) if RM[ti] in (0,1)]
bm=bmesh.new(); vmap={}
def gv(i,dz):
    k=(i,dz)
    if k not in vmap:
        v=RV[i]; vmap[k]=bm.verts.new((v[0], -v[1], v[2]-24.0+dz))
    return vmap[k]
TOP=3000.0; BOT=-3000.0
for ti in sel:
    a,b,c=RT[ti]
    bm.faces.new((gv(a,TOP), gv(b,TOP), gv(c,TOP)))
    bm.faces.new((gv(c,BOT), gv(b,BOT), gv(a,BOT)))
ec=Counter()
for ti in sel:
    t=RT[ti]
    for k in range(3):
        ec[tuple(sorted((int(t[k]), int(t[(k+1)%3]))))]+=1
for (a,b),n in ec.items():
    if n==1: bm.faces.new((gv(a,TOP), gv(a,BOT), gv(b,BOT), gv(b,TOP)))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
mc=bpy.data.meshes.new("cutter"); bm.to_mesh(mc); bm.free()
cut=bpy.data.objects.new("cutter", mc); bpy.context.collection.objects.link(cut)
mod=sub.modifiers.new("b","BOOLEAN"); mod.operation="DIFFERENCE"; mod.object=cut; mod.solver="EXACT"
dg=bpy.context.evaluated_depsgraph_get()
res=bpy.data.meshes.new_from_object(sub.evaluated_get(dg))
print("bool result", len(res.polygons), "uv", [(u.name, len(u.data)) for u in res.uv_layers])
reso=bpy.data.objects.new("res", res); bpy.context.collection.objects.link(reso)
for mat in me.materials:
    if mat.name not in [m.name for m in res.materials]: pass
# join rest + res
bpy.ops.object.select_all(action="DESELECT")
rest.select_set(True); reso.select_set(True); bpy.context.view_layer.objects.active=rest
bpy.ops.object.join()
out=rest
print("joined", len(out.data.polygons), [m.name for m in out.data.materials], np.bincount([p.material_index for p in out.data.polygons]))
bpy.ops.object.select_all(action="DESELECT")
out.select_set(True); bpy.context.view_layer.objects.active=out
bpy.ops.export_scene.fbx(filepath=r"D:\SektorC\Scripts\ge130\cro_bool.fbx", use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE", use_mesh_modifiers=False, add_leaf_bones=False)
print("exported")

