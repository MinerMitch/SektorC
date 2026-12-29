
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
rt = unreal.RenderingLibrary.create_render_target2d(w, 1920, 1080, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc = cap.capture_component2d
cc.texture_target = rt
cc.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame = False
cc.capture_on_movement = False
cc.fov_angle = 90.0
loc, rot = ues.get_level_viewport_camera_info()
cap.set_actor_location_and_rotation(loc, rot, False, True)
def shot(n):
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge130", n + ".png")
groups = {
 "grass": [k for k in acts if ("gras" in k.lower() or "wildkraut" in k.lower())],
 "terrain": ["SM_Gelaende_NordWest","SM_Gelaende_West"],
 "flicken": ["HISM_AAA_Asphaltflicken"],
 "dashes": [k for k in acts if "Dashes" in k or "Markier" in k],
 "strassen": [k for k in acts if k.startswith("SM_Strassen") or "Bordstein" in k],
 "bushes": [k for k in acts if "ebuesch" in k or "Bush" in k or "Hecke" in k],
}
print({g:v for g,v in groups.items()})
shot("h_none")
for g,labs in groups.items():
    comps=[]
    for lb in labs:
        a=acts.get(lb)
        if not a: continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if c.is_visible():
                c.set_visibility(False); comps.append(c)
    shot("h_"+g)
    for c in comps: c.set_visibility(True)
eas.destroy_actor(cap)
print("ok")
