import unreal, math
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rt=unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(-168228+1500,-96320+900,4780+900), unreal.Rotator(roll=0.0, pitch=-25.0, yaw=math.degrees(math.atan2(-900,-1500))))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False
def shot(n):
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "D:/SektorC/Screenshots/ge131/props", n)
labels=[a.get_actor_label() for a in eas.get_all_level_actors()]
for lb in ["HISM_GTA_Bruecken_Stein","HISM_GTA_Bruecken_Fussgaenger","HISM_NWO_Pflanzkuebel","CRO_NWO_Roads_Overlay","HISM_NWO_SM_Schneewall_Bordstein_A","HISM_NWO_SM_Schneewall_Bordstein_B"]:
    a=[x for x in eas.get_all_level_actors() if x.get_actor_label()==lb][0]
    a.set_actor_hidden_in_game(True); shot("h_"+lb+".png"); a.set_actor_hidden_in_game(False)
# also check candidates by name
for lb in labels:
    if any(s in lb.lower() for s in ("bank","bench","sitz","block","kiste","bett","insel","mittel")): print("cand", lb)
eas.destroy_actor(cap)
