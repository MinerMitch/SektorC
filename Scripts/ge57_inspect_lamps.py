import unreal

actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

print("=== HISM & LAMP ACTORS DETAIL ===")
total_instances = 0
for a in actors:
    comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    for c in comps:
        sm = c.static_mesh
        sm_name = sm.get_path_name() if sm else "None"
        if "laterne" in a.get_actor_label().lower() or "laterne" in sm_name.lower() or "lamp" in sm_name.lower():
            cnt = c.get_instance_count()
            total_instances += cnt
            mats = []
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                mats.append(f"{i}:{m.get_path_name() if m else 'None'}")
            bb = sm.get_bounding_box() if sm else None
            bb_str = f"min=({bb.min.x:.1f},{bb.min.y:.1f},{bb.min.z:.1f}) max=({bb.max.x:.1f},{bb.max.y:.1f},{bb.max.z:.1f})" if bb else "None"
            sample_t = c.get_instance_transform(0, world_space=True) if cnt > 0 else None
            st_str = f"loc=({sample_t.translation.x:.1f},{sample_t.translation.y:.1f},{sample_t.translation.z:.1f}) scale=({sample_t.scale3d.x:.2f},{sample_t.scale3d.y:.2f},{sample_t.scale3d.z:.2f})" if sample_t else "None"
            print(f"ACTOR: {a.get_actor_label()} | comp={c.get_name()} | count={cnt}")
            print(f"  mesh={sm_name}")
            print(f"  bbox={bb_str}")
            print(f"  mats={mats}")
            print(f"  sample0={st_str}")

print(f"TOTAL_LAMP_INSTANCES: {total_instances}")

print("\n=== RQ_Leuchte_Licht DETAIL ===")
mat = unreal.EditorAssetLibrary.load_asset("/Game/SektorC/Props/RQ_Leuchte_Licht")
if mat:
    print("Class:", mat.get_class().get_name())
    parent = mat.get_editor_property("parent") if hasattr(mat, "get_editor_property") else None
    print("Parent:", parent.get_path_name() if parent else "None")
    if isinstance(mat, unreal.MaterialInstanceConstant):
        print("ScalarParams:", [(p.parameter_info.name, p.parameter_value) for p in mat.scalar_parameter_values])
        print("VectorParams:", [(p.parameter_info.name, p.parameter_value) for p in mat.vector_parameter_values])
        if parent and isinstance(parent, unreal.Material):
            print("Parent BlendMode:", parent.blend_mode, "ShadingModel:", parent.get_editor_property("shading_model"))

print("\n=== CHECK OTHER ACTORS WITH RQ_Leuchte_Licht ===")
for a in actors:
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            continue
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            if m and "leuchte" in m.get_name().lower():
                print(f"  SMA: {a.get_actor_label()} | mesh={c.static_mesh.get_name() if c.static_mesh else None} | slot={i}:{m.get_name()}")
