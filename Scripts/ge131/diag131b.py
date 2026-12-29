
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/ismscan.py").read().split("res={}")[0])
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); w=ues.get_editor_world()
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rt=unreal.RenderingLibrary.create_render_target2d(w, 960, 540, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False
def shot(n, cx, cy, cz, tx, ty, tz, fov=65.0):
    dx,dy,dz=tx-cx, ty-cy, tz-cz
    yaw=math.degrees(math.atan2(dy,dx)); pitch=math.degrees(math.atan2(dz, math.hypot(dx,dy)))
    cap.set_actor_location_and_rotation(unreal.Vector(cx,cy,cz), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False, True)
    cc.fov_angle=fov
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag2", n)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
def inst(lb,i):
    c=acts[lb].get_component_by_class(unreal.InstancedStaticMeshComponent)
    t=c.get_instance_transform(i, True); b=c.static_mesh.get_bounds()
    return t, b
items=[("lat327","HISM_NWO_Laterne_SM_Strassenlaterne",327),("pfl118","HISM_NWO_Pflanzkuebel",118),("zaun499","HISM_NWO_Zaun_Schmiedeeisen",499),
("ampmast9","HISM_NWO_Ampel_Ampel_Standard_Mast_PhaseB",9),("schalt63","HISM_NWO_Prop_SM_Schaltkasten",63),("hyd90","HISM_SM_Hydrant_Unterflur",90),
("hyd109","HISM_NWO_Prop_SM_Hydrant_Unterflur",109),("hyd133","HISM_NWO_Prop_SM_Hydrant_Unterflur",133),("hyd136","HISM_NWO_Prop_SM_Hydrant_Unterflur",136),
("hyd137","HISM_NWO_Prop_SM_Hydrant_Unterflur",137),("hyd158","HISM_NWO_Prop_SM_Hydrant_Unterflur",158),("hyd281","HISM_NWO_Prop_SM_Hydrant_Unterflur",281),
("poller291","HISM_NWO_Poller_Chemnitz",291),("sch350_44","HISM_NWO_Schild_Schild_350_Fussgaengerueberweg",44)]
for k,lb,i in items:
    t,b=inst(lb,i); L=t.translation
    ctr=t.transform_location(b.origin)
    # ground
    h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(L.x,L.y,L.z+3000), unreal.Vector(L.x,L.y,L.z-3000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    gz=None; gl=None
    if h is not None:
        tt=h.to_tuple()
        if tt[0]: gz=tt[4].z; gl=tt[9].get_actor_label() if tt[9] else None
    print(k, "piv", round(L.x), round(L.y), round(L.z), "ctr", round(ctr.x), round(ctr.y), round(ctr.z), "ext", round(b.box_extent.x), round(b.box_extent.y), round(b.box_extent.z), "ground", gz and round(gz), gl, "rib", [(round(q[0]),q[1]) for q in rib(L.x,L.y)], "vis", acts[lb].get_component_by_class(unreal.InstancedStaticMeshComponent).is_visible())
    x,y,z=L.x,L.y,L.z
    shot(k+"_hi.png", x+900, y+700, z+1600, x, y, z+100, 60)
    shot(k+"_lo.png", x+500, y+400, z+250, x, y, z+80, 70)
eas.destroy_actor(cap)

