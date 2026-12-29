import unreal

EAL = unreal.EditorAssetLibrary
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

# 1. Save all PCG & Foliage assets and current level L_Schlossberg
EAL.save_directory("/Game/SektorC/PCG", only_if_is_dirty=False, recursive=True)
EAL.save_directory("/Game/SektorC/Foliage/Sommer", only_if_is_dirty=False, recursive=True)
saved_lvl = LES.save_current_level()
print("SAVED_LEVEL:", saved_lvl)

# Count total tree instances across 03_Vegetation HISMs
tree_total = 0
for a in EAS.get_all_level_actors():
    if str(a.get_folder_path()) == "03_Vegetation" and a.get_actor_label().startswith("HISM_SM_"):
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            tree_total += c.get_instance_count()
print("TOTAL_HISM_TREES_IN_LEVEL:", tree_total)

# 2. Take main screenshot: street, houses, car, trees & park edge
cam_loc = unreal.Vector(-16950.0, -8120.0, 2260.0)
target = unreal.Vector(-16046.0, -7234.0, 2000.0)
rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target)
UES.set_level_viewport_camera_info(cam_loc, rot)
LES.editor_set_viewport_realtime(True)
LES.editor_invalidate_viewports()
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, r"D:\SektorC\Screenshots\ge43_pcg_trees_preview.png")
LES.editor_invalidate_viewports()
print("SHOT1_REQUESTED")
