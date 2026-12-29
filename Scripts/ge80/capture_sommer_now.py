
import unreal, os
act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eal = unreal.EditorAssetLibrary

# Check MI_Leaf_Laub_Fruehling vs MI_Leaf_Laub_Sommer
for n in ("MI_Leaf_Laub_Fruehling", "MI_Leaf_Laub_Sommer"):
    m = eal.load_asset(f"/Game/SektorC/Materials/Foliage/{n}")
    if m:
        texs = [(str(t.parameter_info.name), t.parameter_value.get_path_name() if t.parameter_value else None) for t in m.texture_parameter_values]
        vecs = [(str(v.parameter_info.name), [round(v.parameter_value.r,2), round(v.parameter_value.g,2), round(v.parameter_value.b,2)]) for v in m.vector_parameter_values]
        print(n, "texs=", texs, "vecs=", vecs)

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

mc = unreal.Vector(-27245, 25177, 1480)
mt = unreal.Vector(-26795, 24727, 1504)
sc = unreal.Vector(-8000, -18000, 1647)
st = unreal.Vector(-6200, -17400, 1647)
lulatsch_loc = unreal.Vector(79835, -159383, 31941)

capture_shot("01_sommer_gras_nah.png",
             unreal.Vector(mc.x, mc.y, mc.z + 95.0),
             unreal.Vector(mt.x + 180.0, mt.y - 180.0, mt.z + 25.0), fov=65.0)
capture_shot("02_sommer_strasse_haeuser.png",
             unreal.Vector(sc.x, sc.y, sc.z + 240.0),
             unreal.Vector(st.x, st.y, st.z + 180.0), fov=75.0)
capture_shot("03_sommer_panorama_lulatsch.png",
             unreal.Vector(-12000.0, 12000.0, 7300.0),
             unreal.Vector(lulatsch_loc.x, lulatsch_loc.y, lulatsch_loc.z - 2500.0), fov=72.0)

dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"DIRTY CHECK: content={len(dc)}, maps={len(dm)}")
