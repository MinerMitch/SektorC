import unreal, os
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
os.makedirs("D:/SektorC/Screenshots/ge130/h5", exist_ok=True)
rt = unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(-159766.3, -88672.6, 6686.36), unreal.Rotator(0.0, -26.4, -14.97))
cc = cap.capture_component2d
cc.texture_target = rt
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
cc.fov_angle = 90.0
labels=sorted(acts)
def has(k, words): return any(x in k.lower() for x in words)
groups = {
 "none": [],
 "ribbon": ["GE118_LeipzigerStr_Asphalt_Ribbon"],
 "cro": ["CRO_NWO_Roads_Overlay","CRO_ChemnitzWest_Roads"],
 "grass": [k for k in labels if has(k,["gras","wildkraut","bush","gebuesch","pcg","verge","kraut","pflanze","weed"])],
 "strassen": [k for k in labels if k.startswith("SM_Strassen") or "Bordstein" in k],
 "flicken": [k for k in labels if has(k,["flicken","dashes","crosswalk","markier","decal","gully","schacht","hydrant","kanal"])],
 "terrain": [k for k in labels if k.startswith("SM_Gelaende")],
 "landscape": [k for k in labels if "Landscape" in k],
 "props": [k for k in labels if has(k,["laub","blatt","leaves","debris","muell","schmutz","puddle","pfütze"])],
}
for g,v in groups.items(): print(g, v)
def shot(n):
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130/h5", n + ".png")
for g,labs in groups.items():
    comps=[]
    for lb in labs:
        a=acts.get(lb)
        if not a: continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.is_visible():
                c.set_visibility(False); comps.append(c)
    shot("h5_"+g)
    for c in comps: c.set_visibility(True)
eas.destroy_actor(cap)
# decals
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.DecalComponent):
        L=c.get_world_location()
        if -175000<L.x<-135000 and -100000<L.y<-78000:
            m=c.get_decal_material()
            print("DECAL", a.get_actor_label(), c.get_name(), m.get_name() if m else None, round(L.x), round(L.y), round(L.z), c.is_visible())
print("ok")

