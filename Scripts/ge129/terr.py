
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
dm = unreal.DynamicMesh()
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab.startswith("SM_Gelaende") or lab.startswith("SM_A72_Ext_Terrain") or lab in ("SC_Landscape_Schlossberg",):
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if not comps: continue
        m = comps[0].static_mesh
        counts = {}
        for lt in ["SOURCE_MODEL", "RENDER_DATA", "HI_RES_SOURCE_MODEL"]:
            lod = unreal.GeometryScriptMeshReadLOD()
            lod.set_editor_property("lod_type", getattr(unreal.GeometryScriptLODType, lt))
            try:
                unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), lod, True)
                counts[lt] = dm.get_triangle_count()
            except Exception as e:
                counts[lt] = "ERR"
        custom = None
        try: custom = unreal.GeometryScript_Collision.static_mesh_has_customized_collision(m)
        except Exception as e: custom = str(e)[:40]
        print(lab, m.get_path_name(), counts, "nanite", m.get_editor_property("nanite_settings").get_editor_property("enabled"), "customcoll", custom, "scale", a.get_actor_scale3d())
