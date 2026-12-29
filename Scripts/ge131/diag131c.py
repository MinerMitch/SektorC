
import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rt=unreal.RenderingLibrary.create_render_target2d(w, 960, 540, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False
def shot(n, cx, cy, cz, tx, ty, tz, fov=65.0):
    dx,dy,dz=tx-cx, ty-cy, tz-cz
    yaw=math.degrees(math.atan2(dy,dx)); pitch=math.degrees(math.atan2(dz, math.hypot(dx,dy)))
    cap.set_actor_location_and_rotation(unreal.Vector(cx,cy,cz), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False, True)
    cc.fov_angle=fov
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag3", n)
items={"amp36":(-108249,-56477,4987),"sch306":(-174665,-98304,4996),"sch314":(-187068,-96450,5337),"sch350":(-107424,-57695,4994),"vert87":(-133169,-77531,5459),
"info5":(-83361,-42643,4118),"pfl103":(-156571,-90248,4907),"pfl154":(-116006,-64234,5135),"lat39":(-155368,-89536,4912),"bridge":(-170900,-98000,4850)}
for k,(x,y,z) in items.items():
    shot(k+".png", x+1100, y+800, z+700, x, y, z+60)
    shot(k+"_b.png", x-1300, y-500, z+500, x, y, z+60)
eas.destroy_actor(cap)
print("ok")

