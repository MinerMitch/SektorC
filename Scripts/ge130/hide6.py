import unreal, os
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
os.makedirs("D:/SektorC/Screenshots/ge130/h6", exist_ok=True)
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(-159766.3, -88672.6, 6686.36), unreal.Rotator(0.0, -26.4, -14.97))
cc = cap.capture_component2d
cc.texture_target = rt
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
cc.fov_angle = 90.0
labels=sorted(acts)
groups = {"none": []}
for k in labels:
    if k.startswith("HISM_") or k.startswith("SC_PCG") or "Spline" in acts[k].get_class().get_name() or k.startswith("BP_"):
        groups[k]=[k]
def shot(n):
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130/h6", n + ".png")
for g,labs in groups.items():
    comps=[]
    for lb in labs:
        a=acts.get(lb)
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.is_visible():
                c.set_visibility(False); comps.append(c)
    shot(g.replace("/","_"))
    for c in comps: c.set_visibility(True)
eas.destroy_actor(cap)
print("groups", len(groups))
print("ok")

