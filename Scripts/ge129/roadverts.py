
import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
want = ["GE118_LeipzigerStr_Asphalt_Ribbon","GE117_SM_Borna_Bridge","GE116_SM_B95_Chunk2_Roehrsdorf_A72","SM_A72_Ext_Road_00","SC_KreuzChemnitz_Complete_GE126","CRO_ChemnitzWest_Roads","CRO_NWO_Roads_Overlay","SM_Strassen_Fahrbahn_v6","SC_Salzstrasse_Corridor_GE111","SM_Strassen_Chemnitz_West"]
pool = unreal.DynamicMeshPool() if hasattr(unreal,'DynamicMeshPool') else None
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
    mats=[]
    try:
        mm = unreal.GeometryScript_Materials.get_all_triangle_material_i_ds(dm)
        mats = list(mm[1].convert_index_list_to_array() if hasattr(mm[1],'convert_index_list_to_array') else mm[1])
    except Exception as e:
        mats=str(e)
    xf = c.get_world_transform()
    V=[]
    for v in vl.convert_vector_list_to_array() if hasattr(vl,'convert_vector_list_to_array') else vl:
        w = unreal.MathLibrary.transform_location(xf, v)
        V.append((round(w.x,1),round(w.y,1),round(w.z,1)))
    T = [tuple(t.to_tuple()) if hasattr(t,'to_tuple') else tuple(t) for t in (tl.convert_triangle_list_to_array() if hasattr(tl,'convert_triangle_list_to_array') else tl)]
    names=[c.get_material(i).get_name() if c.get_material(i) else None for i in range(c.get_num_materials())]
    out[lab]=dict(V=V,T=T,M=mats,names=names, scale=str(c.get_world_scale()))
    print(lab, len(V), len(T), names, type(mats), (mats[:5] if not isinstance(mats,str) else mats))
json.dump(out, open("D:/SektorC/Scripts/ge129/roadverts.json","w"))
