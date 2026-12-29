
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d; comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.fov_angle = 60.0
p=(-273606.7,-217356.8,3663.5)
cap.set_actor_location_and_rotation(unreal.Vector(p[0],p[1],p[2]+2500), unreal.Rotator(0,-90,0), False, True)
comps=[]
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if c.is_visible(): comps.append((a.get_actor_label(), c))
comps.sort(key=lambda x: x[0])
print(len(comps))
import json
log=[]
def shoot(name):
    comp.capture_scene(); unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge129", name)
step=0
idx=list(range(len(comps)))
groups=[idx]
# iterative split: hide half, see later via images; do fixed 16 groups
N=16
for g in range(N):
    sel=[comps[i] for i in idx if i % N == g]
    for l,c in sel: c.set_visibility(False, False)
    shoot("bin_%02d.png"%g)
    for l,c in sel: c.set_visibility(True, False)
    log.append([g, [l for l,c in sel]])
json.dump(log, open("D:/SektorC/Scripts/ge129/bin_groups.json","w"))
eas.destroy_actor(cap)
print("done")
