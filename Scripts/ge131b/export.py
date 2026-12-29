import unreal, struct, array, os
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
os.makedirs("D:/SektorC/Scripts/ge131b/cur", exist_ok=True)
want=["SM_Gebaeude_NordWest","GE118_LeipzigerStr_Asphalt_Ribbon","CRO_NWO_Roads_Overlay","SM_Gelaende_NordWest","SM_Strassen_Buergersteige_v6","SM_Strassen_Markierungen_v6","SM_Gelaende_West","SM_Gebaeude_West","CRO_ChemnitzWest_Roads"]
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab not in want: continue
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    m=c.static_mesh
    dm=unreal.DynamicMesh()
    opts=unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod=unreal.GeometryScriptMeshReadLOD()
    lod.lod_type=unreal.GeometryScriptLODType.HI_RES_SOURCE_MODEL
    r=unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(m, dm, opts, lod)
    dm=r[0] if isinstance(r,tuple) else dm
    tri=unreal.GeometryScript_MeshQueries.get_all_triangle_indices(dm, False)
    verts=unreal.GeometryScript_MeshQueries.get_all_vertex_positions(dm, False)
    tl=tri[1] if isinstance(tri,tuple) else tri
    vl=verts[1] if isinstance(verts,tuple) else verts
    V=vl.convert_vector_list_to_array() if hasattr(vl,'convert_vector_list_to_array') else vl
    T=tl.convert_triangle_list_to_array() if hasattr(tl,'convert_triangle_list_to_array') else tl
    mm=unreal.GeometryScript_Materials.get_all_triangle_material_i_ds(dm)
    ml=mm[1] if isinstance(mm,tuple) else mm
    Ms=ml.convert_index_list_to_array() if hasattr(ml,'convert_index_list_to_array') else ml
    xf=c.get_world_transform()
    va=array.array('d')
    for v in V:
        wv=unreal.MathLibrary.transform_location(xf, v)
        va.extend((wv.x,wv.y,wv.z))
    ta=array.array('i')
    for t in T:
        tt=t.to_tuple() if hasattr(t,'to_tuple') else tuple(t)
        ta.extend(int(q) for q in tt)
    ma=array.array('i', [int(q) for q in Ms])
    with open("D:/SektorC/Scripts/ge131b/cur/%s.bin"%lab,"wb") as f:
        f.write(struct.pack('iii', len(V), len(T), len(Ms)))
        va.tofile(f); ta.tofile(f); ma.tofile(f)
    print(lab, m.get_path_name(), len(V), len(T), len(Ms), [c.get_material(i).get_name() if c.get_material(i) else None for i in range(c.get_num_materials())], "vis", c.is_visible())
# other building-like actors
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if any(k in lab.lower() for k in ['gebaeude','haus','building','haeuser']):
        comps=a.get_components_by_class(unreal.StaticMeshComponent)
        print("BLD", lab, a.get_class().get_name(), [(cc.get_name(), cc.static_mesh.get_name() if cc.static_mesh else None, cc.get_instance_count() if hasattr(cc,'get_instance_count') else '-', cc.is_visible()) for cc in comps], a.get_editor_property('hidden'))

