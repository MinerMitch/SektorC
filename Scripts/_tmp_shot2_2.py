import sys; sys.argv = ['shot', '2', r'D:\SektorC\Screenshots\schlossteich_wiesen_gelaender.png']

import unreal, sys, math

shot_idx = int(sys.argv[1])
out_path = sys.argv[2]

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

# Ensure daylight for preview screenshots
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "SC_Sonne":
        r = a.get_actor_rotation()
        if r.pitch > -8.0:
            r.pitch = -30.0
            r.yaw = -130.0
            a.set_actor_rotation(r, False)
            lc = a.get_component_by_class(unreal.DirectionalLightComponent)
            if lc:
                lc.set_intensity(6.5)

if shot_idx == 1:
    # 1. Schlossberg Stuetzmauern & Zaeune
    tgt = unreal.Vector(7964.0, -9560.0, 1460.0)
    cam = unreal.Vector(7964.0 - 950.0, -9560.0 - 750.0, 1800.0)
elif shot_idx == 2:
    # 2. Schlossteichpark Wiesen, Ufergelaender & Park-Requisiten
    tgt = unreal.Vector(8350.0, -14667.0, 1700.0)
    cam = unreal.Vector(8350.0 + 1150.0, -14667.0 + 900.0, 2060.0)
else:
    # 3. Wohnstrasse / Vorgartenmauern, Zaeune & Strassen-Requisiten
    tgt = unreal.Vector(2897.0, -18511.0, 1580.0)
    cam = unreal.Vector(2897.0 - 900.0, -18511.0 + 950.0, 1920.0)

rot = unreal.MathLibrary.find_look_at_rotation(cam, tgt)
UES.set_level_viewport_camera_info(cam, rot)
LES.editor_set_viewport_realtime(True)
LES.editor_invalidate_viewports()
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, out_path)
LES.editor_invalidate_viewports()
print("SHOT_TRIGGERED:", shot_idx, out_path)


