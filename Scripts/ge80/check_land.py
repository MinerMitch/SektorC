
import unreal
eal = unreal.EditorAssetLibrary

m_win = eal.load_asset("/Game/SektorC/Materials/Winter_v2/M_Landscape_Winter_v2")
m_som = eal.load_asset("/Game/SektorC/Materials/Sommer_v1/M_Landscape_Sommer_v1")
for name, m in [("WIN", m_win), ("SOM", m_som)]:
    props = {}
    for p in ("used_with_landscape", "used_with_static_lighting", "used_with_instanced_static_meshes", "blend_mode", "shading_model"):
        try:
            props[p] = m.get_editor_property(p)
        except Exception as e:
            props[p] = f"ERR:{e}"
    print(name, props)

# Check SC_Landscape_Schlossberg LandscapeComponent material_instances
act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in act_sub.get_all_level_actors():
    if a.get_actor_label() == "SC_Landscape_Schlossberg":
        lcomps = a.get_components_by_class(unreal.LandscapeComponent)
        lc0 = lcomps[0]
        for p in ("override_material", "material_instances", "material_instances_dynamic"):
            try:
                print("lc0", p, "=", lc0.get_editor_property(p))
            except Exception as e:
                print("lc0", p, "ERR:", e)

# Check SM_Baum_Laub_Gross_Fruehling materials
sm_f = eal.load_asset("/Game/SektorC/Foliage/Fruehling/SM_Baum_Laub_Gross_Fruehling")
if sm_f:
    for i in range(sm_f.get_num_sections(0)):
        print("Fruehling tree mat", i, "=", sm_f.get_material(i).get_path_name() if sm_f.get_material(i) else None)
