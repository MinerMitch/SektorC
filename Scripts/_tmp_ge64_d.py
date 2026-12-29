import unreal
EAS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
UES=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
dn=[a for a in EAS.get_all_level_actors() if a.get_class().get_name()=='SektorCDayNightManager'][0]
dn.call_method('SetTimeOfDay',args=(15.9167,))
cam=unreal.Vector(9114,-8610,1720)
UES.set_level_viewport_camera_info(cam,unreal.MathLibrary.find_look_at_rotation(cam,unreal.Vector(7964,-9560,1460)))
L=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); L.editor_set_viewport_realtime(True); L.editor_invalidate_viewports()
unreal.AutomationLibrary.take_high_res_screenshot(1280,720,r"D:\SektorC\Screenshots\ge64_dusk.png")



unreal.SystemLibrary.execute_console_command(None,"HighResShot 1280x720 filename=D:/SektorC/Screenshots/ge64_daemmerung.png")
