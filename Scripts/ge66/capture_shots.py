
import unreal, os

UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = UES.get_editor_world()

out_dir = r"D:\SektorC\Screenshots\ge66"
os.makedirs(out_dir, exist_ok=True)

# Create transient render target (never saved, keeps dirty=0)
rt = unreal.RenderingLibrary.create_render_target2d(
    world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8
)

curb_pt = unreal.Vector(7069.0, -16292.0, 1658.2)
shots = [
    # 0: Curb close-up
    ("01_bordstein_nah.png",
     unreal.Vector(curb_pt.x + 210.0, curb_pt.y + 180.0, curb_pt.z + 115.0),
     unreal.Vector(curb_pt.x - 40.0, curb_pt.y - 30.0, curb_pt.z + 5.0)),
    # 1: Street + Sidewalks + Roofs view
    ("02_strasse_daecher_schnee.png",
     unreal.Vector(curb_pt.x - 1400.0, curb_pt.y + 1100.0, curb_pt.z + 1050.0),
     unreal.Vector(curb_pt.x + 500.0, curb_pt.y - 300.0, curb_pt.z + 250.0)),
    # 2: Park meadows + slopes + roofs (Schlossteichpark / Schlossberg)
    ("03_wiesen_park_daecher.png",
     unreal.Vector(8350.0 + 1350.0, -14667.0 + 1100.0, 2250.0),
     unreal.Vector(7800.0, -13800.0, 1650.0)),
]

cap_actor = EAS.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0), transient=True)
cap_comp = cap_actor.capture_component2d
cap_comp.set_editor_property("texture_target", rt)
cap_comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
cap_comp.set_editor_property("capture_every_frame", False)
cap_comp.set_editor_property("capture_on_movement", False)
cap_comp.set_editor_property("fov_angle", 65.0)

for fname, cam, tgt in shots:
    rot = unreal.MathLibrary.find_look_at_rotation(cam, tgt)
    cap_actor.set_actor_location_and_rotation(cam, rot, False, True)
    cap_comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, fname)
    print("CAPTURED:", os.path.join(out_dir, fname))

EAS.destroy_actor(cap_actor)

# Verify dirty packages remain 0
dirty_pkgs = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"DIRTY_CHECK: content={len(dirty_pkgs)}, maps={len(dirty_maps)}")
