import unreal, json
EAL=unreal.EditorAssetLibrary
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
DIR="/Game/SektorC/LeipzigerStrFix_GE130"
crodel=json.load(open(r"D:\SektorC\Scripts\ge130\crodel.json"))
terr=json.load(open(r"D:\SektorC\Scripts\ge130\terrmove.json"))
grass=json.load(open(r"D:\SektorC\Scripts\ge130\grassrm.json"))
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
def dup(src_mesh, name):
    dst=DIR+"/"+name
    if not EAL.does_asset_exist(dst):
        EAL.duplicate_asset(src_mesh.get_path_name().split('.')[0], dst)
    return EAL.load_asset(dst)
report={}
# road overlays: delete triangles
for lab,name in [("CRO_NWO_Roads_Overlay","SM_GE130_CRO_NWO_Roads_Overlay_Cut2"),("CRO_ChemnitzWest_Roads","SM_GE130_CRO_ChemnitzWest_Roads_Cut")]:
    a=acts[lab]; c=a.get_component_by_class(unreal.StaticMeshComponent)
    src=c.static_mesh
    dst=dup(src,name)
    dm=read_dm(src)
    before=dm.get_triangle_count()
    dele=[int(x) for x in crodel[lab]]
    il=unreal.GeometryScript_List.convert_array_to_index_list(dele, unreal.GeometryScriptIndexType.TRIANGLE)
    if isinstance(il,tuple): il=il[0]
    r=unreal.GeometryScript_MeshEdits.delete_triangles_from_mesh(dm, il)
    write_dm(dm,dst)
    a.modify(); c.modify()
    c.set_static_mesh(dst)
    report[lab]=(src.get_path_name(), dst.get_path_name(), before, dm.get_triangle_count(), len(dele))
# terrain: lower vertices
for lab,name in [("SM_Gelaende_NordWest","SM_GE130_Gelaende_NordWest"),("SM_Gelaende_West","SM_GE130_Gelaende_West")]:
    a=acts[lab]; c=a.get_component_by_class(unreal.StaticMeshComponent)
    src=c.static_mesh
    dst=dup(src,name)
    dm=read_dm(src)
    xf=c.get_world_transform()
    n=0
    for vi,zz in terr[lab]:
        vi=int(vi)
        r=unreal.GeometryScript_MeshQueries.get_vertex_position(dm, vi)
        p=r[0] if isinstance(r,tuple) else r
        wp=unreal.MathLibrary.transform_location(xf, p)
        np_=unreal.MathLibrary.inverse_transform_location(xf, unreal.Vector(wp.x, wp.y, float(zz)))
        unreal.GeometryScript_MeshEdits.set_vertex_position(dm, vi, np_, True)
        n+=1
    write_dm(dm,dst)
    a.modify(); c.modify()
    c.set_static_mesh(dst)
    report[lab]=(src.get_path_name(), dst.get_path_name(), n)
# grass instances
for lab,comps in grass.items():
    a=acts.get(lab)
    if not a: print("missing", lab); continue
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        if c.get_name() in comps:
            ids=sorted(comps[c.get_name()], reverse=True)
            a.modify(); c.modify()
            ok=0
            for i in ids:
                if c.remove_instance(i): ok+=1
            report[lab+"|"+c.get_name()]=(len(ids), ok, c.get_instance_count())
for k,v in report.items(): print(k, v)
