import unreal, json, math
from collections import Counter
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
rib=acts["GE118_LeipzigerStr_Asphalt_Ribbon"].get_component_by_class(unreal.StaticMeshComponent)
print("rib mats", [(i, rib.get_material(i).get_path_name() if rib.get_material(i) else None) for i in range(rib.get_num_materials())])
dm=unreal.DynamicMesh()
r=unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(rib.static_mesh, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
dm=r[0] if isinstance(r,tuple) else dm
tl=unreal.GeometryScript_MeshQueries.get_all_triangle_i_ds(dm) if hasattr(unreal.GeometryScript_MeshQueries,"get_all_triangle_i_ds") else None
xf=rib.get_world_transform()
n=unreal.GeometryScript_MeshQueries.get_num_triangle_i_ds(dm)
print("tris", n)
mids=Counter()
samples=[]
for ti in range(n):
    if not unreal.GeometryScript_MeshQueries.is_valid_triangle_id(dm, ti): continue
    p=unreal.GeometryScript_MeshQueries.get_triangle_positions(dm, ti)
    pts=[q for q in p if isinstance(q, unreal.Vector)]
    if len(pts)<3: continue
    c=unreal.Vector((pts[0].x+pts[1].x+pts[2].x)/3,(pts[0].y+pts[1].y+pts[2].y)/3,(pts[0].z+pts[1].z+pts[2].z)/3)
    cw=xf.transform_location(c)
    mid=unreal.GeometryScript_Materials.get_triangle_material_id(dm, ti)
    mid=mid[0] if isinstance(mid,tuple) else mid
    mids[mid]+=1
    samples.append((cw.x,cw.y,cw.z,mid))
print("mids", mids)
def stack(x,y):
    out=[]; z0=60000.0
    for _ in range(10):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-20000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if not h: break
        t=h.to_tuple()
        if not t[0]: break
        a=t[9]
        out.append((round(t[4].z,1), (a.get_actor_label() if a else "?")))
        z0=t[4].z-1.5
    return out
tops=Counter(); bad=[]
for (x,y,z,mid) in samples:
    s=stack(x,y)
    if not s: tops["none"]+=1; continue
    tops[(mid, s[0][1])]+=1
    if s[0][1] != "GE118_LeipzigerStr_Asphalt_Ribbon":
        bad.append((round(x),round(y),round(z),mid,s[:4]))
for k,v in tops.most_common(30): print(k,v)
print("bad", len(bad))
cb=Counter((b[3],b[4][0][1]) for b in bad)
print(cb.most_common(30))
json.dump({"samples":samples,"bad":bad}, open(r"D:\SektorC\Scripts\ge130\scan2.json","w"))
