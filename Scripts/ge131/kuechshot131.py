
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
rt=unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False
def shot(n, cx, cy, cz, tx, ty, tz, fov=70.0):
    dx,dy,dz=tx-cx, ty-cy, tz-cz
    yaw=math.degrees(math.atan2(dy,dx)); pitch=math.degrees(math.atan2(dz, math.hypot(dx,dy)))
    cap.set_actor_location_and_rotation(unreal.Vector(cx,cy,cz), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False, True)
    cc.fov_angle=fov
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag18", n)
x,y,z=-115600,-64900,5130
# road axis approx from dashes: (-116364,-64497)->(-115805,-64075)
ax,ay=559,422; L=math.hypot(ax,ay); ax/=L; ay/=L
for s in (-3500, 3500):
    shot("drv_%d.png"%s, x+ax*s, y+ay*s, z+160, x, y, z+100)
shot("side.png", x-ay*2500, y+ax*2500, z+300, x, y, z+150)
shot("side2.png", x+ay*2500, y-ax*2500, z+300, x, y, z+150)
eas.destroy_actor(cap)

