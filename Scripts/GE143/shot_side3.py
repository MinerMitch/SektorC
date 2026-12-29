import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

def look_at_rot(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, max(math.hypot(dx, dy), 1.0)))
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)

yaw = math.radians(75.37)
px = (-math.sin(yaw), math.cos(yaw))
src = (27858.0 - px[0]*1600.0, -3227.0 - px[1]*1600.0, 850.0)
dst = (27858.0, -3227.0, 330.0)
ues.set_level_viewport_camera_info(unreal.Vector(*src), look_at_rot(src, dst))
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "C:/Users/heini/ge143_side.png")
print("ok", src)
