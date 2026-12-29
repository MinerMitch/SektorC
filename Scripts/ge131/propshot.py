import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rt=unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False; cc.fov_angle=70.0
items={"pfl103":(-156734,-89967,4906),"pfl118":(-197671,-98202,5245),"pfl154":(-115700,-64891,5158),
"vert87":(-132753,-78125,5385),"schalt63":(-106944,-56685,4791),"ampel36":(-108119,-56834,4795),"ampelmast9":(-107618,-56251,4753),
"laterne327":(-185686,-97617,5123),"laterne39":(-155531,-89255,4945),"info5":(-83413,-42450,4100),
"limo_rot":(-172275,-97566,4956),"limo_grau5":(-81634,-39212,4005),"limo_grau19":(-141920,-82840,5370),"kombi7":(-95467,-49012,4663),
"schneewall209":(-73832,-34843,3394),"poller290":(-189346,-96017,5209),"schild55":(-174665,-98554,4844)}
for k,(x,y,z) in items.items():
    for tag,dist,ang in (("a",1400,0),):
        cx=x+dist*0.75; cy=y+dist*0.66
        yaw=math.degrees(math.atan2(y-cy, x-cx))
        cap.set_actor_location_and_rotation(unreal.Vector(cx,cy,z+650), unreal.Rotator(roll=0.0, pitch=-22.0, yaw=yaw), False, True)
        cc.capture_scene(); cc.capture_scene()
        unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131/props", k+".png")
eas.destroy_actor(cap)
print("ok")
