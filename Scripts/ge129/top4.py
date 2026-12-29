
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d; comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.fov_angle = 60.0
p=(-273606.7,-217356.8,3663.5)
cap.set_actor_location_and_rotation(unreal.Vector(p[0],p[1],p[2]+5000), unreal.Rotator(0,-90,0), False, True)
groups={}
for l,a in acts.items():
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        groups.setdefault(c.get_class().get_name(), []).append((l,c))
print({k:len(v) for k,v in groups.items()})
i=0
for k,v in groups.items():
    if k in ("StaticMeshComponent","HierarchicalInstancedStaticMeshComponent","InstancedStaticMeshComponent"): continue
    for l,c in v: c.set_visibility(False, False)
    comp.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge129", "hidecls_%02d.png"%i)
    for l,c in v: c.set_visibility(True, False)
    print(i,k); i+=1
eas.destroy_actor(cap)
