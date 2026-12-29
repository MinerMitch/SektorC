import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

def look_at_rot(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, max(math.hypot(dx, dy), 1.0)))
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)

yaw = math.radians(75.37)
ax = (math.cos(yaw), math.sin(yaw))
px = (-math.sin(yaw), math.cos(yaw))

# side view from downstream, looking across the bridge so slope is visible
src = (27858.0 - px[0]*1400.0, -3227.0 - px[1]*1400.0, 700.0)
dst = (27858.0, -3227.0, 340.0)
rot = look_at_rot(src, dst)
ues.set_level_viewport_camera_info(unreal.Vector(*src), rot)
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "C:/Users/heini/ge143_editor_side.png")
print("side", src, rot)

# left end close
ex = 27858.0 + ax[0]*(-450.0)
ey = -3227.0 + ax[1]*(-450.0)
src2 = (ex - px[0]*500.0 - ax[0]*250.0, ey - px[1]*500.0 - ax[1]*250.0, 560.0)
dst2 = (ex, ey, 360.0)
ues.set_level_viewport_camera_info(unreal.Vector(*src2), look_at_rot(src2, dst2))
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "C:/Users/heini/ge143_editor_end_neg.png")
print("neg", src2)

ex = 27858.0 + ax[0]*(450.0)
ey = -3227.0 + ax[1]*(450.0)
src3 = (ex - px[0]*500.0 + ax[0]*250.0, ey - px[1]*500.0 + ax[1]*250.0, 620.0)
dst3 = (ex, ey, 400.0)
ues.set_level_viewport_camera_info(unreal.Vector(*src3), look_at_rot(src3, dst3))
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "C:/Users/heini/ge143_editor_end_pos.png")
print("pos", src3)
