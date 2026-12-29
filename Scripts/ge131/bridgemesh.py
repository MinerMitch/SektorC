import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label()=="HISM_GTA_Bruecken_Fussgaenger":
        c=a.get_component_by_class(unreal.InstancedStaticMeshComponent)
        m=c.static_mesh
        print(m.get_path_name(), "instances", c.get_instance_count())
        print("mats", [ (m.get_material(i).get_name() if m.get_material(i) else None) for i in range(len(m.static_materials))])
        for i in range(c.get_instance_count()):
            t=c.get_instance_transform(i, True)
            print(i, round(t.translation.x), round(t.translation.y), round(t.translation.z), round(t.rotation.rotator().yaw), round(t.scale3d.x,2), round(t.scale3d.y,2), round(t.scale3d.z,2))
        dm=unreal.DynamicMesh()
        opt=unreal.GeometryScriptCopyMeshFromAssetOptions()
        lod=unreal.GeometryScriptMeshReadLOD()
        dm, out = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(m, dm, opt, lod)
        print("tris", dm.get_triangle_count())
        # connected components
        try:
            comps = unreal.GeometryScript_MeshDecomposition
            print([x for x in dir(comps) if 'component' in x.lower()])
        except Exception as e: print(e)
