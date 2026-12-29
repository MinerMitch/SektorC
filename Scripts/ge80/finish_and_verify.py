
import unreal, os, sys, time
sys.path.insert(0, r"D:\SektorC\Scripts")
import importlib, switch_season
importlib.reload(switch_season)

act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eal = unreal.EditorAssetLibrary

# 1. Scale up any grass HISMs that haven't been scaled yet (if median scale < 1.8)
scaled = 0
for a in act_sub.get_all_level_actors():
    if a.get_actor_label().startswith("HISM_Gras_"):
        for hc in a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent):
            cnt = hc.get_instance_count()
            if cnt == 0:
                continue
            xf0 = hc.get_instance_transform(0, world_space=True)
            if xf0.scale3d.x < 1.75:
                new_xfs = []
                for i in range(cnt):
                    xf = hc.get_instance_transform(i, world_space=True)
                    sc = xf.scale3d
                    xf.scale3d = unreal.Vector(sc.x * 1.75, sc.y * 1.75, sc.z * 1.15)
                    new_xfs.append(xf)
                hc.clear_instances()
                hc.add_instances(new_xfs, False)
                scaled += cnt
print(f"Scaled remaining {scaled} grass instances.")

# 2. Check LandscapeComponent properties on SC_Landscape_Schlossberg so landscape_material updates 100%
for a in act_sub.get_all_level_actors():
    if a.get_actor_label() == "SC_Landscape_Schlossberg":
        lcomps = a.get_components_by_class(unreal.LandscapeComponent)
        print(f"Landscape has {len(lcomps)} LandscapeComponents.")
        if lcomps:
            lc0 = lcomps[0]
            print("  lc0 override_material:", lc0.get_editor_property("override_material"))

# 3. Check Fruehling tree HISM visibility/bounds
for a in act_sub.get_all_level_actors():
    if a.get_actor_label() == "HISM_SM_Baum_Laub_Gross_Sommer":
        hcs = a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)
        print("Kern tree actor:", a.get_actor_label(), "hidden_ed:", a.is_hidden_ed(), "count:", hcs[0].get_instance_count() if hcs else 0)

# Helper to force Landscape material refresh on all LandscapeComponents
def force_landscape_mat(mat_path):
    m = eal.load_asset(mat_path)
    for a in act_sub.get_all_level_actors():
        if a.get_actor_label() == "SC_Landscape_Schlossberg":
            a.set_editor_property("landscape_material", m)
            for lc in a.get_components_by_class(unreal.LandscapeComponent):
                lc.set_editor_property("override_material", m)
            print("Applied override_material on all LandscapeComponents ->", mat_path.split("/")[-1])

# Wait for shaders
def wait_shaders():
    try:
        unreal.AssetCompilingManager.get().finish_all_compilation()
    except Exception:
        pass
    time.sleep(1.5)

shot_dir = r"D:\SektorC\Screenshots\ge80"
os.makedirs(shot_dir, exist_ok=True)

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

# Camera coordinates from earlier verified spots
mc = unreal.Vector(-27245, 25177, 1480)
mt = unreal.Vector(-26795, 24727, 1504)
sc = unreal.Vector(-8000, -18000, 1647)
st = unreal.Vector(-6200, -17400, 1647)
lulatsch_loc = unreal.Vector(79835, -159383, 31941)

# 1) FRUEHLING preview
switch_season.apply_season("fruehling", save=False)
force_landscape_mat("/Game/SektorC/Materials/Fruehling_v1/MI_Landscape_Fruehling_v1")
wait_shaders()
capture_shot("04_fruehling_preview.png",
             unreal.Vector(mc.x, mc.y, mc.z + 115.0),
             unreal.Vector(mt.x + 250.0, mt.y - 250.0, mt.z + 35.0), fov=68.0)

# 2) SOMMER final + save
switch_season.apply_season("sommer", save=False)
force_landscape_mat("/Game/SektorC/Materials/Sommer_v1/MI_Landscape_Sommer_v1")
wait_shaders()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"FINAL SAVED: dirty_content={len(dc)}, dirty_maps={len(dm)}")

capture_shot("01_sommer_gras_nah.png",
             unreal.Vector(mc.x, mc.y, mc.z + 95.0),
             unreal.Vector(mt.x + 180.0, mt.y - 180.0, mt.z + 25.0), fov=65.0)
capture_shot("02_sommer_strasse_haeuser.png",
             unreal.Vector(sc.x, sc.y, sc.z + 240.0),
             unreal.Vector(st.x, st.y, st.z + 180.0), fov=75.0)
capture_shot("03_sommer_panorama_lulatsch.png",
             unreal.Vector(-12000.0, 12000.0, 7300.0),
             unreal.Vector(lulatsch_loc.x, lulatsch_loc.y, lulatsch_loc.z - 2500.0), fov=72.0)
print("RECAPTURE_DONE")
