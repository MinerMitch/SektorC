import sys; sys.argv = ['shot', '2', r'C:\Users\heini\Downloads\sektorc_shots\schlossteich_wiesen_gelaender.png']

import unreal, sys, math, os

shot_idx = int(sys.argv[1]) if len(sys.argv) > 1 else 1
out_path = sys.argv[2]

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

for a in eas.get_all_level_actors():
    if a.get_actor_label() == "SC_Sonne":
        r = a.get_actor_rotation()
        if r.pitch > -5.0:
            r.pitch = -32.0
            r.yaw = -135.0
            a.set_actor_rotation(r, False)
            lc = a.get_component_by_class(unreal.DirectionalLightComponent)
            if lc:
                lc.set_intensity(6.0)

def look_at(cam, tgt):
    dx, dy, dz = tgt[0] - cam[0], tgt[1] - cam[1], tgt[2] - cam[2]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    rot = unreal.Rotator()
    rot.roll = 0.0
    rot.pitch = pitch
    rot.yaw = yaw
    return rot

if shot_idx == 1:
    tgt = (7964.0, -9560.0, 1450.0)
    cam = (7964.0 - 950.0, -9560.0 - 750.0, 1780.0)
elif shot_idx == 2:
    tgt = (8350.0, -14667.0, 1720.0)
    cam = (8350.0 + 1100.0, -14667.0 + 850.0, 2050.0)
else:
    tgt = (2897.0, -18511.0, 1580.0)
    cam = (2897.0 - 900.0, -18511.0 + 950.0, 1920.0)

ues.set_level_viewport_camera_info(unreal.Vector(*cam), look_at(cam, tgt))
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, out_path)
print("TRIGGERED SHOT", shot_idx, "->", out_path)


