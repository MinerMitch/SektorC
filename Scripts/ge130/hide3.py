import unreal, json
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
line=json.load(open(r"D:\SektorC\Scripts\ge130\ribbon_line.json"))
rt = unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc = cap.capture_component2d
cc.texture_target = rt
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
cc.fov_angle = 60.0
groups = {
 "cro": ["CRO_NWO_Roads_Overlay"],
 "terrain": [k for k in acts if k.startswith("SM_Gelaende")],
 "grass": [k for k in acts if ("gras" in k.lower() or "wildkraut" in k.lower() or "bush" in k.lower())],
 "strassen": [k for k in acts if k.startswith("SM_Strassen") or "Bordstein" in k],
 "ribbon": ["GE118_LeipzigerStr_Asphalt_Ribbon"],
 "flicken": [k for k in acts if "Flicken" in k or "Dashes" in k or "Crosswalk" in k],
}
print({g:v for g,v in groups.items()})
spots={"vp":12, "jct":11, "r13":13}
def shot(n, idx):
    x,y,z=line[idx]
    cap.set_actor_location_and_rotation(unreal.Vector(x,y,z+7000), unreal.Rotator(0.0,-90.0,0.0), False, True)
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130/h3", n + ".png")
for s,idx in spots.items(): shot("h3_none_"+s, idx)
for g,labs in groups.items():
    comps=[]
    for lb in labs:
        a=acts.get(lb)
        if not a: continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.is_visible():
                c.set_visibility(False); comps.append(c)
    for s,idx in spots.items(): shot("h3_"+g+"_"+s, idx)
    for c in comps: c.set_visibility(True)
eas.destroy_actor(cap)
print("ok")
