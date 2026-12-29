
import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
want = ["GE118_LeipzigerStr_Asphalt_Ribbon","CRO_NWO_Roads_Overlay","SM_Strassen_NordWest","SM_NWO_Bordsteine_NordWest","SM_Gelaende_NordWest","SM_Strassen_West","SM_Gelaende_West","SM_NWO_Bordsteine_West"]
out={}
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab not in want: continue
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    m = c.static_mesh
    dm = unreal.DynamicMesh()
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD()
    lod.lod_type = unreal.GeometryScriptLODType.HI_RES_SOURCE_MODEL
    r = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(m, dm, opts, lod)
    dm = r[0] if isinstance(r, tuple) else dm
    tri = unreal.GeometryScript_MeshQueries.get_all_triangle_indices(dm, True)
    verts = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, True)
    tl = tri[1] if isinstance(tri, tuple) else tri
    vl = verts[1] if isinstance(verts, tuple) else verts
    try:
        mm = unreal.GeometryScript_Materials.get_all_triangle_material_i_ds(dm)
        ml = mm[1] if isinstance(mm, tuple) else mm
        mats = list(ml.convert_index_list_to_array() if hasattr(ml,'convert_index_list_to_array') else ml)
    except Exception as e:
        mats=str(e)
    xf = c.get_world_transform()
    V=[]
    for v in (vl.convert_vector_list_to_array() if hasattr(vl,'convert_vector_list_to_array') else vl):
        wv = unreal.MathLibrary.transform_location(xf, v)
        V.append((round(wv.x,1),round(wv.y,1),round(wv.z,1)))
    T = [tuple(t.to_tuple()) if hasattr(t,'to_tuple') else tuple(t) for t in (tl.convert_triangle_list_to_array() if hasattr(tl,'convert_triangle_list_to_array') else tl)]
    names=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())]
    L=a.get_actor_location()
    out[lab]=dict(V=V,T=T,M=mats,names=names, mesh=m.get_path_name(), actor_loc=[L.x,L.y,L.z], actor_rot=[a.get_actor_rotation().roll,a.get_actor_rotation().pitch,a.get_actor_rotation().yaw], scale=[a.get_actor_scale3d().x,a.get_actor_scale3d().y,a.get_actor_scale3d().z])
    from collections import Counter
    print(lab, m.get_path_name(), len(V), len(T), names, Counter(mats) if not isinstance(mats,str) else mats, "loc", L, a.get_actor_rotation(), a.get_actor_scale3d())
json.dump(out, open("D:/SektorC/Scripts/ge130/roadverts.json","w"))
print("saved")
