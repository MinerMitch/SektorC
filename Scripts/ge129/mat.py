
import unreal
m = unreal.load_asset("/Game/SektorC/BridgeCollisionFix_GE125/M_Autobahn_Asphalt_Dark_GE125")
print(m.get_class().get_name(), m.get_path_name())
for p in ("blend_mode","shading_model","two_sided","used_with_nanite","material_domain"):
    try: print(p, m.get_editor_property(p))
    except Exception as e: print(p, e)
mel = unreal.MaterialEditingLibrary
print("scalars", mel.get_scalar_parameter_names(m) if hasattr(mel,"get_scalar_parameter_names") else "")
try:
    print("exprs", mel.get_num_material_expressions(m))
except Exception as e: print(e)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        for i in range(c.get_num_materials()):
            mm=c.get_material(i)
            if mm and "GE125" in mm.get_path_name() and "Dark" in mm.get_path_name():
                print("used", a.get_actor_label(), i, mm.get_path_name()); break
