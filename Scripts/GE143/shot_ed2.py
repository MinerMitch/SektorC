import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

def look_at_rot(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, max(math.hypot(dx, dy), 1.0)))
    return unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)

yaw = math.radians(75.37)
px = (-math.sin(yaw), math.cos(yaw))
# stand back along river, opposite of stone bridge, so deck is visible
# stone bridge is negative px from earlier? stone is +x -y from bridge, px is (-0.968, 0.253), so stone is along -px.
# camera behind bridge toward +px
src = (27858.0 + px[0]*900.0, -3227.0 + px[1]*900.0, 620.0)
dst = (27858.0 - px[0]*200.0, -3227.0 - px[1]*200.0, 360.0)
rot = look_at_rot(src, dst)
ues.set_level_viewport_camera_info(unreal.Vector(*src), rot)
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "C:/Users/heini/ge143_editor_bridge2.png")
print("src", src, rot)
