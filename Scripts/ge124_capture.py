import unreal, os, math

actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ed_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ed_sub.get_editor_world()

# Set Offroad vehicle flush on road surface (Z = 1897.5 instead of 1921.5)
for a in actor_sub.get_all_level_actors():
    if a.get_actor_label() == "BP_SektorC_Offroad_Salzstrasse37":
        loc = a.get_actor_location()
        a.set_actor_location(unreal.Vector(loc.x, loc.y, 1897.5), False, True)
        print("GROUNDED_OFFROAD:", a.get_actor_location())

out_dir = "D:/SektorC/Screenshots/ge124"
rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)

def look_at_rot(src, dst):
    dx = dst.x - src.x
    dy = dst.y - src.y
    dz = dst.z - src.z
    yaw = math.degrees(math.atan2(dy, dx))
    horiz = math.hypot(dx, dy)
    pitch = math.degrees(math.atan2(dz, horiz))
    return unreal.Rotator(0.0, pitch, yaw)

shots = [
    ("01_salzstrasse_vehicles.png", unreal.Vector(-15850.0, -6820.0, 2180.0), unreal.Vector(-15940.0, -7420.0, 1950.0)),
    ("02_offroad_patrol_closeup.png", unreal.Vector(-15350.0, -7300.0, 2050.0), unreal.Vector(-15697.0, -7610.0, 1955.0)),
]

cap = actor_sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.capture_every_frame = False
comp.capture_on_movement = False
comp.fov_angle = 75.0

for fname, loc, tgt in shots:
    cap.set_actor_location_and_rotation(loc, look_at_rot(loc, tgt), False, True)
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, fname)

actor_sub.destroy_actor(cap)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("QA_IN_PIE:", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
print("QA_DIRTY_MAPS:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
print("QA_DIRTY_CONTENT:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))