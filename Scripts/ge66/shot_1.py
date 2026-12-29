
import unreal

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

curb_pt = unreal.Vector(7069.0, -16292.0, 1658.2)

shots = [
    # 0: Curb close-up
    (r"D:\SektorC\Screenshots\ge66\01_bordstein_nah.png",
     unreal.Vector(curb_pt.x + 210.0, curb_pt.y + 180.0, curb_pt.z + 115.0),
     unreal.Vector(curb_pt.x - 40.0, curb_pt.y - 30.0, curb_pt.z + 5.0)),
    # 1: Street + Sidewalks + Roofs view
    (r"D:\SektorC\Screenshots\ge66\02_strasse_daecher_schnee.png",
     unreal.Vector(curb_pt.x - 1400.0, curb_pt.y + 1100.0, curb_pt.z + 1050.0),
     unreal.Vector(curb_pt.x + 500.0, curb_pt.y - 300.0, curb_pt.z + 250.0)),
    # 2: Park meadows + slopes + roofs (Schlossteichpark / Schlossberg)
    (r"D:\SektorC\Screenshots\ge66\03_wiesen_park_daecher.png",
     unreal.Vector(8350.0 + 1350.0, -14667.0 + 1100.0, 2250.0),
     unreal.Vector(7800.0, -13800.0, 1650.0)),
]

out_path, cam, tgt = shots[1]
rot = unreal.MathLibrary.find_look_at_rotation(cam, tgt)
UES.set_level_viewport_camera_info(cam, rot)
LES.editor_set_viewport_realtime(True)
LES.editor_invalidate_viewports()
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, out_path)
LES.editor_invalidate_viewports()
print("SHOT_OK:", 1, out_path)
