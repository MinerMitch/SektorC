
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d; comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
sp=acts["GE129_Lane_B95_in"].get_component_by_class(unreal.SplineComponent)
p=sp.get_location_at_distance_along_spline(2085*100, unreal.SplineCoordinateSpace.WORLD)
f=sp.get_direction_at_distance_along_spline(2085*100, unreal.SplineCoordinateSpace.WORLD)
loc=(p.x+f.x*1500, p.y+f.y*1500, p.z+400)
yaw=math.degrees(math.atan2(-f.y,-f.x))
cap.set_actor_location_and_rotation(unreal.Vector(*loc), unreal.Rotator(0,-12,yaw), False, True)
for lab in ["GE121_B95_Roehrsdorf_Guardrails"]:
    acts[lab].set_is_temporarily_hidden_in_editor(True)
    comp.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge129", "hide_ge121.png")
    acts[lab].set_is_temporarily_hidden_in_editor(False)
for lab in [l for l in acts if l.startswith("GE117_Bridge_Guardrail")]:
    acts[lab].set_is_temporarily_hidden_in_editor(True)
comp.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge129", "hide_ge117.png")
for lab in [l for l in acts if l.startswith("GE117_Bridge_Guardrail")]:
    acts[lab].set_is_temporarily_hidden_in_editor(False)
eas.destroy_actor(cap)
print("ok")
