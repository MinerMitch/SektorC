
import unreal, os, math

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = ues.get_editor_world()

# 1. Check how M_Gebaeude_v6_PBR handles NormalTex (does it use TextureSample node?)
for mp in ["/Game/SektorC/Map/Gebaeude_v6/Materials/M_Gebaeude_v6_PBR",
           "/Game/SektorC/Materials/Winter_v2/M_Gebaeude_Winter_WetBase",
           "/Game/SektorC/Materials/Winter_v2/M_Bordstein_Granit_Winter"]:
    m = unreal.load_asset(mp)
    if not m: continue
    print(f"\nMAT {m.get_name()}: ts_norm={m.get_editor_property('tangent_space_normal')}, two_sided={m.get_editor_property('two_sided')}")

# 2. Check UV range of SM_Gebaeude_v6_Glas (is each window pane [0..1] in UV0?!)
sm_g = unreal.load_asset("/Game/SektorC/Map/Gebaeude_v6/SM_Gebaeude_v6_Glas")
md_g = sm_g.get_static_mesh_description(0)
u_min, u_max, v_min, v_max = 1e9, -1e9, 1e9, -1e9
for ti in range(0, md_g.get_triangle_count(), max(1, md_g.get_triangle_count() // 1000)):
    vis = md_g.get_triangle_vertex_instances(unreal.TriangleID(ti))
    for vi in vis:
        uv = md_g.get_vertex_instance_uv(vi, 0)
        u_min = min(u_min, uv.x); u_max = max(u_max, uv.x)
        v_min = min(v_min, uv.y); v_max = max(v_max, uv.y)
print(f"\nSM_Gebaeude_v6_Glas UV0 range: U=[{u_min:.3f}, {u_max:.3f}], V=[{v_min:.3f}, {v_max:.3f}]")

# Check sample triangle UV of SM_Gebaeude_v6_Glas
for ti in [0, 100, 1000, 5000]:
    vis = md_g.get_triangle_vertex_instances(unreal.TriangleID(ti))
    pts = [md_g.get_vertex_position(md_g.get_vertex_instance_vertex(vi)) for vi in vis]
    uvs = [md_g.get_vertex_instance_uv(vi, 0) for vi in vis]
    e1 = pts[1] - pts[0]; e2 = pts[2] - pts[0]
    fn = -e1.cross(e2)
    if fn.length() > 1e-4: fn = fn / fn.length()
    print(f"  Glas tri {ti}: N=({fn.x:.2f},{fn.y:.2f},{fn.z:.2f}) uvs=[({uvs[0].x:.2f},{uvs[0].y:.2f}), ({uvs[1].x:.2f},{uvs[1].y:.2f}), ({uvs[2].x:.2f},{uvs[2].y:.2f})]")

# 3. Check sample triangles of SM_Strassen_Buergersteige_v6 (both poly groups: 0=Bordstein, 1=Buergersteig)
sm_b = unreal.load_asset("/Game/SektorC/Map/Strassen_v6/SM_Strassen_Buergersteige_v6")
md_b = sm_b.get_static_mesh_description(0)
pg_counts = {}
for ti in range(0, md_b.get_triangle_count(), max(1, md_b.get_triangle_count() // 3000)):
    tid = unreal.TriangleID(ti)
    pg = md_b.get_triangle_polygon_group(tid).to_tuple() if hasattr(md_b.get_triangle_polygon_group(tid), "to_tuple") else str(md_b.get_triangle_polygon_group(tid))
    vis = md_b.get_triangle_vertex_instances(tid)
    pts = [md_b.get_vertex_position(md_b.get_vertex_instance_vertex(vi)) for vi in vis]
    fn = -(pts[1] - pts[0]).cross(pts[2] - pts[0])
    if fn.length() < 1e-4: continue
    fn = fn / fn.length()
    kind = "UP" if fn.z > 0.7 else ("DOWN" if fn.z < -0.7 else "SIDE")
    k = (pg, kind)
    pg_counts[k] = pg_counts.get(k, 0) + 1
print("\nSM_Strassen_Buergersteige_v6 polygroup face orientations:", pg_counts)

# 4. Capture close-up BEFORE shots of:
#    - building corner + plinth + windows on Side A (no tree blocking)
#    - opposite building corner + plinth + windows on Side B (no tree blocking)
#    - curb close-up on Salzstrasse
out_dir = r"D:\SektorC\Screenshots\ge74"
ppv = next((a for a in eas.get_all_level_actors() if a.get_class().get_name() == "PostProcessVolume"), None)
rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
cap_actor = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
cap_comp = cap_actor.capture_component2d
cap_comp.texture_target = rt
cap_comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
cap_comp.capture_every_frame = False
cap_comp.capture_on_movement = False
cap_comp.fov_angle = 55.0
if ppv:
    s = ppv.settings
    s.override_dynamic_global_illumination_method = True
    s.dynamic_global_illumination_method = unreal.DynamicGlobalIlluminationMethod.NONE
    s.override_reflection_method = True
    s.reflection_method = unreal.ReflectionMethod.NONE
    cap_comp.post_process_settings = s
    cap_comp.post_process_blend_weight = 1.0

def snap(cam_loc, target_loc, filename):
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target_loc)
    cap_actor.set_actor_location_and_rotation(cam_loc, rot, False, True)
    for _ in range(5):
        cap_comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, filename)
    print("CAPTURED:", filename)

# Close-up of building corner & curb near (-4668, -14389, 1522) and (-4231, -17912, 1659)
snap(unreal.Vector(-4400.0, -14600.0, 1750.0), unreal.Vector(-5200.0, -14100.0, 1850.0), "before_close_cornerA.png")
snap(unreal.Vector(-4200.0, -17600.0, 1850.0), unreal.Vector(-3500.0, -18400.0, 1950.0), "before_close_cornerB.png")
snap(unreal.Vector(-3900.0, -14800.0, 1720.0), unreal.Vector(-4668.0, -14389.0, 1522.0), "before_close_curb.png")
cap_actor.destroy_actor()
