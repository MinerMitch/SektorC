
import unreal, os, sys, math
sys.path.insert(0, r"D:\SektorC\Scripts")
import importlib, switch_season
importlib.reload(switch_season)

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
shot_dir = r"D:\SektorC\Screenshots\ge80"
os.makedirs(shot_dir, exist_ok=True)

def trace_top(x, y):
    hit = unreal.SystemLibrary.line_trace_single(
        world,
        unreal.Vector(x, y, 50000.0),
        unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    if hit:
        d = hit.to_tuple()
        if d[0] and d[9]:
            return d[5], d[7], d[9].get_actor_label()
    return None, None, None

def capture_shot(filename, cam_loc, look_at, fov=70.0):
    rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cap = act_sub.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc)
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, look_at)
    cap.set_actor_rotation(rot, False)
    comp = cap.capture_component2d
    comp.texture_target = rt
    comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
    comp.fov_angle = fov
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, shot_dir, filename)
    act_sub.destroy_actor(cap)
    p_no_ext = os.path.join(shot_dir, filename)
    p_png = p_no_ext if filename.endswith(".png") else p_no_ext + ".png"
    if os.path.exists(p_no_ext) and not filename.endswith(".png"):
        os.replace(p_no_ext, p_png)
    print(f"Captured {p_png} ({os.path.getsize(p_png)//1024 if os.path.exists(p_png) else 0} KB)")

# Find Lulatsch location for panorama target
lulatsch_loc = unreal.Vector(80000.0, -90000.0, 12000.0)
for a in act_sub.get_all_level_actors():
    if "lulatsch" in a.get_actor_label().lower() and "schornstein" in a.get_actor_label().lower():
        bo, be = a.get_actor_bounds(False)
        lulatsch_loc = unreal.Vector(bo.x, bo.y, bo.z + be.z * 0.35)
        print(f"Found Lulatsch target: ({lulatsch_loc.x:.0f}, {lulatsch_loc.y:.0f}, {lulatsch_loc.z:.0f})")
        break

# Find a great meadow spot with lots of 3D grass (checking HISM_Gras_Kern near center)
meadow_spot = None
for a in act_sub.get_all_level_actors():
    if a.get_actor_label() == "HISM_Gras_Kern":
        for hc in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
            if "wildblumen" in hc.get_name().lower() and hc.get_instance_count() > 20:
                # Pick a wildflower clump near (-25000..25000) that has clear meadow 6m in front
                for i in range(0, hc.get_instance_count(), max(1, hc.get_instance_count() // 80)):
                    xf = hc.get_instance_transform(i, world_space=True)
                    p = xf.translation
                    if abs(p.x) < 28000 and abs(p.y) < 28000:
                        p_cam, _, lbl_c = trace_top(p.x - 450, p.y + 450)
                        if p_cam and lbl_c == "SC_Landscape_Schlossberg" and abs(p_cam.z - p.z) < 120:
                            meadow_spot = (p_cam, p)
                            break
                if meadow_spot:
                    break

if not meadow_spot:
    p0, _, _ = trace_top(0, 0)
    meadow_spot = (unreal.Vector(-450, 450, (p0.z if p0 else 2000)), unreal.Vector(0, 0, (p0.z if p0 else 2000)))
print(f"Meadow spot: cam=({meadow_spot[0].x:.0f},{meadow_spot[0].y:.0f},{meadow_spot[0].z:.0f}) -> tgt=({meadow_spot[1].x:.0f},{meadow_spot[1].y:.0f},{meadow_spot[1].z:.0f})")

# Find a clean street spot with buildings & sidewalk nearby
street_spot = None
for x in range(-20000, 20001, 2000):
    for y in range(-20000, 20001, 2000):
        p, _, lbl = trace_top(x, y)
        if p and lbl == "SM_Strassen_Fahrbahn_v6":
            p2, _, lbl2 = trace_top(x + 1800, y + 600)
            if p2 and lbl2 in ("SM_Strassen_Fahrbahn_v6", "SM_Strassen_Buergersteige_v6"):
                street_spot = (p, p2)
                break
    if street_spot:
        break
if not street_spot:
    p0, _, _ = trace_top(0, 0)
    street_spot = (unreal.Vector(0, 0, p0.z if p0 else 2000), unreal.Vector(1800, 600, p0.z if p0 else 2000))
print(f"Street spot: ({street_spot[0].x:.0f},{street_spot[0].y:.0f},{street_spot[0].z:.0f})")

# 1. Switch to FRUEHLING and take 04_fruehling_preview.png
switch_season.apply_season("fruehling", save=False)
mc, mt = meadow_spot
capture_shot(
    "04_fruehling_preview.png",
    unreal.Vector(mc.x, mc.y, mc.z + 115.0),
    unreal.Vector(mt.x + 250.0, mt.y - 250.0, mt.z + 35.0),
    fov=68.0
)

# 2. Switch to SOMMER and save!
switch_season.apply_season("sommer", save=True)

# Shot 1: Close-up of 3D summer grass + wildflowers + summer trees
capture_shot(
    "01_sommer_gras_nah.png",
    unreal.Vector(mc.x, mc.y, mc.z + 95.0),
    unreal.Vector(mt.x + 180.0, mt.y - 180.0, mt.z + 25.0),
    fov=65.0
)

# Shot 2: Summer street with dry asphalt, buildings, roofs, trees & meadow
sc, st = street_spot
capture_shot(
    "02_sommer_strasse_haeuser.png",
    unreal.Vector(sc.x, sc.y, sc.z + 240.0),
    unreal.Vector(st.x, st.y, st.z + 180.0),
    fov=75.0
)

# Shot 3: Elevated Summer Panorama over Schlossberg & NWO sectors toward Lulatsch
pano_base, _, _ = trace_top(-12000.0, 12000.0)
pz = (pano_base.z if pano_base else 2500.0) + 4800.0
capture_shot(
    "03_sommer_panorama_lulatsch.png",
    unreal.Vector(-12000.0, 12000.0, pz),
    unreal.Vector(lulatsch_loc.x, lulatsch_loc.y, lulatsch_loc.z - 2500.0),
    fov=72.0
)

print("ALL_SHOTS_AND_SAVE_DONE")
