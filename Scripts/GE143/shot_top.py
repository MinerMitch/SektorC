import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

def look_at_rot(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, max(math.hypot(dx, dy), 1.0)))
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)

src = (27858.0, -3227.0, 2200.0)
dst = (27858.0 + 10.0, -3227.0, 350.0)
ues.set_level_viewport_camera_info(unreal.Vector(*src), unreal.Rotator(roll=0.0, pitch=-89.0, yaw=75.37))
unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), "HighResShot 1920x1080 filename=C:/Users/heini/ge143_top.png")
print("top")
