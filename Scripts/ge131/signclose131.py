
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
rt=unreal.RenderingLibrary.create_render_target2d(w, 960, 540, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False
def shot(n, cx, cy, cz, tx, ty, tz, fov=40.0):
    dx,dy,dz=tx-cx, ty-cy, tz-cz
    yaw=math.degrees(math.atan2(dy,dx)); pitch=math.degrees(math.atan2(dz, math.hypot(dx,dy)))
    cap.set_actor_location_and_rotation(unreal.Vector(cx,cy,cz), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False, True)
    cc.fov_angle=fov
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag16", n)
c=comp("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg")
for i in (44,8):
    L=c.get_instance_transform(i,True).translation
    shot("s%d.png"%i, L.x-400, L.y-250, L.z+120, L.x, L.y, L.z+20)
    shot("s%db.png"%i, L.x+400, L.y+250, L.z+120, L.x, L.y, L.z+20)
    ign=[]; z0=L.z+5000; hits=[]
    for n in range(10):
        h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(L.x,L.y,z0), unreal.Vector(L.x,L.y,L.z-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
        if h is None: break
        tt=h.to_tuple()
        if not tt[0]: break
        a=tt[9]; hits.append((a.get_actor_label() if a else "?", round(tt[4].z)))
        ign.append(a); z0=tt[4].z-0.5
    print(i, round(L.z), hits)
eas.destroy_actor(cap)

