import unreal, os
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
os.makedirs("D:/SektorC/Screenshots/ge130/h4", exist_ok=True)
rt = unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(-159766.3, -88672.6, 6686.36), unreal.Rotator(0.0, -26.4, -14.97))
cc = cap.capture_component2d
cc.texture_target = rt
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
cc.fov_angle = 90.0
labels=sorted(acts)
groups = {
 "none": [],
 "ribbon": ["GE118_LeipzigerStr_Asphalt_Ribbon"],
 "cro": ["CRO_NWO_Roads_Overlay"],
 "grass": [k for k in labels if ("gras" in k.lower() or "wildkraut" in k.lower() or "bush" in k.lower() or "pcg" in k.lower() or "verge" in k.lower())],
 "strassen": [k for k in labels if k.startswith("SM_Strassen") or "Bordstein" in k],
 "flicken": [k for k in labels if "Flicken" in k or "Dashes" in k or "Crosswalk" in k],
 "terrain": [k for k in labels if k.startswith("SM_Gelaende")],
 "landscape": [k for k in labels if "Landscape" in k],
}
for g,v in groups.items(): print(g, v)
def shot(n):
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130/h4", n + ".png")
for g,labs in groups.items():
    comps=[]
    for lb in labs:
        a=acts.get(lb)
        if not a: continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.is_visible():
                c.set_visibility(False); comps.append(c)
    shot("h4_"+g)
    for c in comps: c.set_visibility(True)
eas.destroy_actor(cap)
print("ok")
