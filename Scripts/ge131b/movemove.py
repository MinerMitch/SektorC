import unreal, json
EAL=unreal.EditorAssetLibrary
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
DIR="/Game/SektorC/M1TestfahrtFix_GE131"
if not EAL.does_directory_exist(DIR): EAL.make_directory(DIR)
moves={"nw":{"73":[0,1900],"77":[0,1900],"471":[0,950],"498":[0,-720],"499":[0,1900]},"west":{"101":[-80,170]}}
comps=json.load(open("D:/SektorC/Scripts/ge131b/comps.json"))
def read_dm(mesh):
    dm=unreal.DynamicMesh()
    opts=unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod=unreal.GeometryScriptMeshReadLOD()
    lod.lod_type=unreal.GeometryScriptLODType.HI_RES_SOURCE_MODEL
    r=unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh, dm, opts, lod)
    return r[0] if isinstance(r,tuple) else dm
def write_dm(dm, dst):
    wopts=unreal.GeometryScriptCopyMeshToAssetOptions()
    wopts.enable_recompute_normals=False
    wopts.enable_recompute_tangents=False
    wlod=unreal.GeometryScriptMeshWriteLOD()
    return unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, dst, wopts, wlod, True)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
plan=[("SM_Gebaeude_NordWest","nw","SM_GE131_M1_SM_Gebaeude_NordWest_Moved"),("SM_Gebaeude_West","west","SM_GE131_M1_SM_Gebaeude_West_Moved")]
for lab,key,name in plan:
    a=acts[lab]; c=a.get_component_by_class(unreal.StaticMeshComponent)
    src=c.static_mesh
    srcpath=src.get_path_name().split('.')[0]
    if srcpath.startswith(DIR):
        print("already fixed?", lab, srcpath); continue
    dstp=DIR+"/"+name
    if not EAL.does_asset_exist(dstp):
        EAL.duplicate_asset(srcpath, dstp)
    dst=EAL.load_asset(dstp)
    dm=read_dm(src)
    moved=0
    for comp,tris in comps[key].items():
        dx,dy=moves[key][comp]
        vids=set()
        for t in tris:
            r=unreal.GeometryScript_MeshQueries.get_triangle_indices(dm, int(t))
            tri=r[0] if isinstance(r,tuple) else r
            vids.update(int(q) for q in tri.to_tuple())
        for vi in vids:
            r=unreal.GeometryScript_MeshQueries.get_vertex_position(dm, vi)
            p=r[0] if isinstance(r,tuple) else r
            unreal.GeometryScript_MeshEdits.set_vertex_position(dm, vi, unreal.Vector(p.x+dx, p.y+dy, p.z), True)
            moved+=1
        print(lab, "comp", comp, "shift", dx, dy, "verts", len(vids), "tris", len(tris))
    w=write_dm(dm,dst)
    a.modify(); c.modify()
    c.set_static_mesh(dst)
    print(lab, "src", srcpath, "->", c.static_mesh.get_path_name(), "moved verts", moved, "tris", dm.get_triangle_count())
    EAL.save_asset(dstp, False)

