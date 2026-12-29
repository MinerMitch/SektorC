
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
rt=unreal.RenderingLibrary.create_render_target2d(w, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap=eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
cc=cap.capture_component2d; cc.texture_target=rt; cc.capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
cc.capture_every_frame=False; cc.capture_on_movement=False
def shot(n, cx, cy, cz, tx, ty, tz, fov=70.0):
    dx,dy,dz=tx-cx, ty-cy, tz-cz
    yaw=math.degrees(math.atan2(dy,dx)); pitch=math.degrees(math.atan2(dz, math.hypot(dx,dy)))
    cap.set_actor_location_and_rotation(unreal.Vector(cx,cy,cz), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), False, True)
    cc.fov_angle=fov
    cc.capture_scene(); cc.capture_scene()
    unreal.RenderingLibrary.export_render_target(w, rt, "C:/Users/heini/ge131_stage/diag20", n)
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        if not c.static_mesh or 'Bruecke' not in c.static_mesh.get_name(): continue
        for i in range(c.get_instance_count()):
            t=c.get_instance_transform(i,True); L=t.translation
            if (L.x+170000)**2+(L.y+97800)**2 < 6000**2:
                b=c.static_mesh.get_bounds()
                print(a.get_actor_label(), c.static_mesh.get_name(), i, round(L.x), round(L.y), round(L.z), "yaw", round(t.rotation.rotator().yaw), "sc", t.scale3d, "org", b.origin, "ext", b.box_extent, "col", c.get_collision_enabled())
x,y,z=-169000,-97900,4900
shot("w.png", x-3500, y, z+160, x, y, z+100)
shot("e.png", x+3500, y, z+160, x, y, z+100)
shot("top.png", x, y-1, z+6000, x, y, z)
eas.destroy_actor(cap)

