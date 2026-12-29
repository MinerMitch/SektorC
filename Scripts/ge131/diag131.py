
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
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag", n)
items={"lat327":(-185809,-97679,5323),"amp36":(-108024,-56991,4895),"ampmast9":(-107639,-56241,4853),"schalt63":(-106943,-56685,4857),
"sch306_55":(-174665,-98554,4940),"sch314_11":(-187067,-96600,5250),"sch350_8":(-107650,-57306,4940),"sch350_44":(-74524,-33819,3500),
"schnee209":(-73833,-34842,3420),"schnee210":(-74514,-33891,3440),"limorot1":(-172274,-97568,5043),"zaun499":(-197319,-98232,5300),"zaun500":(-197533,-98340,5300),
"vert87":(-132753,-78124,5433),"poller290":(-189430,-96026,5240),"info5":(-83413,-42450,4182),"pfl103":(-156734,-89966,4957),"pfl118":(-197671,-98202,5295),"pfl154":(-115700,-64891,5208),"lat39":(-155394,-89272,5045),
"limograu5":(-81634,-39212,4100),"limograu19":(-141920,-82840,5460),"kombi7":(-95467,-49012,4760)}
for k,(x,y,z) in items.items():
    shot(k+".png", x+1100, y+800, z+700, x, y, z+60)
eas.destroy_actor(cap)
print("ok")

