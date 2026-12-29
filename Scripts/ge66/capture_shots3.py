
import unreal, os

UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = UES.get_editor_world()

out_dir = r"D:\SektorC\Screenshots\ge66"
os.makedirs(out_dir, exist_ok=True)
rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)

# Salzstrasse lamp 5: (-38733.3, 7223.6, 2179.0), fwd=(0.476, 0.879, 0) points out over the road!
curb_pt = unreal.Vector(-38733.3, 7223.6, 2179.0)
fwd = unreal.Vector(0.476, 0.879, 0.0)   # road direction
right = unreal.Vector(0.879, -0.476, 0.0) # along curb

shots = [
    # 0: Close-up from the street side looking obliquely at the granite curb face, stone joints, slush base & snowy sidewalk
    ("01_bordstein_nah.png",
     curb_pt + fwd * 220.0 + right * 240.0 + unreal.Vector(0, 0, 72.0),
     curb_pt + fwd * 10.0 - right * 60.0 + unreal.Vector(0, 0, 8.0)),
    # 1: Street + Curbs + Sidewalks + Snow-covered Roofs along Salzstrasse
    ("02_strasse_daecher_schnee.png",
     curb_pt + fwd * 450.0 - right * 1400.0 + unreal.Vector(0, 0, 620.0),
     curb_pt + fwd * 150.0 + right * 700.0 + unreal.Vector(0, 0, 380.0)),
    # 2: Schlossteichpark meadows, paths & thick-snow roofs in background
    ("03_wiesen_park_daecher.png",
     unreal.Vector(8350.0 + 1350.0, -14667.0 + 1100.0, 2250.0),
     unreal.Vector(7800.0, -13800.0, 1750.0)),
]

cap_actor = EAS.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0), transient=True)
cap_comp = cap_actor.capture_component2d
cap_comp.set_editor_property("texture_target", rt)
cap_comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
cap_comp.set_editor_property("capture_every_frame", False)
cap_comp.set_editor_property("capture_on_movement", False)
cap_comp.set_editor_property("fov_angle", 58.0)

for fname, cam, tgt in shots:
    rot = unreal.MathLibrary.find_look_at_rotation(cam, tgt)
    cap_actor.set_actor_location_and_rotation(cam, rot, False, True)
    cap_comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, fname)
    print("CAPTURED:", os.path.join(out_dir, fname))

EAS.destroy_actor(cap_actor)
dirty_pkgs = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"DIRTY_CHECK: content={len(dirty_pkgs)}, maps={len(dirty_maps)}")
