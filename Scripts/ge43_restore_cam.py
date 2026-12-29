import unreal
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
cam_loc = unreal.Vector(-16950.0, -8120.0, 2260.0)
target = unreal.Vector(-16046.0, -7234.0, 2000.0)
UES.set_level_viewport_camera_info(cam_loc, unreal.MathLibrary.find_look_at_rotation(cam_loc, target))
LES.editor_invalidate_viewports()
