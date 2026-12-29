import unreal
EAS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
UES=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
acts=EAS.get_all_level_actors()
dn=[a for a in acts if a.get_class().get_name()=='SektorCDayNightManager'][0]
dn.call_method('SetTimeOfDay',args=(21.0,))
md=[a for a in acts if a.get_actor_label()=='SC_Mond_Scheibe'][0]
ml=md.get_actor_location(); print("MOON",ml, md.static_mesh_component.is_visible())
cam=unreal.Vector(9114,-8610,1720)
UES.set_level_viewport_camera_info(cam,unreal.MathLibrary.find_look_at_rotation(cam,ml))
unreal.AutomationLibrary.take_high_res_screenshot(1280,720,r"D:\SektorC\Screenshots\ge64_mond.png")

