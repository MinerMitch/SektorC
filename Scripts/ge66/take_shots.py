
import unreal, os, time

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

# Ensure clear winter daylight (14:00 look) for crisp material verification — don't save lighting change
orig_sun_rot = None
sun_actor = None
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "SC_Sonne":
        sun_actor = a
        orig_sun_rot = a.get_actor_rotation()
        if orig_sun_rot.pitch > -15.0:
            r = unreal.Rotator(0.0, -28.0, -135.0)
            a.set_actor_rotation(r, False)

# Find a real street lamp near Salzstrasse/Schlossstrasse to frame a true curb close-up!
curb_pt = unreal.Vector(2897.0, -18511.0, 1580.0)
for a in EAS.get_all_level_actors():
    if a.get_actor_label() in ("HISM_SM_Strassenlaterne", "HISM_SM_Strassenlaterne_Salzstrasse"):
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        if comps and comps[0].get_instance_count() > 0:
            # Pick a lamp near the middle of the list
            idx = min(15, comps[0].get_instance_count() - 1)
            tf = comps[0].get_instance_transform(idx, world_space=True)
            curb_pt = tf.translation
            print("CURB_REF_LAMP:", a.get_actor_label(), idx, curb_pt)
            break

shots = [
    # 1. Curb close-up: low oblique angle ~2.2m away looking right at the curb edge & sidewalk
    (r"D:\SektorC\Screenshots\ge66\01_bordstein_nah.png",
     unreal.Vector(curb_pt.x + 210.0, curb_pt.y + 180.0, curb_pt.z + 115.0),
     unreal.Vector(curb_pt.x - 40.0, curb_pt.y - 30.0, curb_pt.z + 5.0)),
    # 2. Street + Sidewalks + Roofs view
    (r"D:\SektorC\Screenshots\ge66\02_strasse_daecher_schnee.png",
     unreal.Vector(curb_pt.x - 1400.0, curb_pt.y + 1100.0, curb_pt.z + 1050.0),
     unreal.Vector(curb_pt.x + 500.0, curb_pt.y - 300.0, curb_pt.z + 250.0)),
    # 3. Park meadows + slopes + roofs (Schlossteichpark / Schlossberg)
    (r"D:\SektorC\Screenshots\ge66\03_wiesen_park_daecher.png",
     unreal.Vector(8350.0 + 1350.0, -14667.0 + 1100.0, 2250.0),
     unreal.Vector(7800.0, -13800.0, 1650.0)),
]

import sys
idx = int(sys.argv[1])
out_path, cam, tgt = shots[idx]
rot = unreal.MathLibrary.find_look_at_rotation(cam, tgt)
UES.set_level_viewport_camera_info(cam, rot)
LES.editor_set_viewport_realtime(True)
LES.editor_invalidate_viewports()
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, out_path)
LES.editor_invalidate_viewports()
print("SHOT_OK:", idx, out_path)
