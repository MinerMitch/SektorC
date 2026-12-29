import unreal, os
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ed_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

for a in actor_sub.get_all_level_actors():
    if a.get_actor_label() in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37"):
        for comp in a.get_components_by_class(unreal.MeshComponent):
            print("COMP:", a.get_actor_label(), comp.get_name(), "num_mats=", comp.get_num_materials())
            for i in range(comp.get_num_materials()):
                m = comp.get_material(i)
                print(f"  slot {i}: {m.get_path_name() if m else None}")

# Shot 1: Overview of Salzstrasse 37 with both Chaos Vehicles
ed_sub.set_level_viewport_camera_info(unreal.Vector(-16650.0, -7650.0, 2200.0), unreal.Rotator(0.0, -14.0, 15.0))
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, "ge124_01_salzstrasse_vehicles.png")
print("SHOT1_SENT")