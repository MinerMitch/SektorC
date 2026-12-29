
import unreal, os

UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = UES.get_editor_world()

out_dir = r"D:\SektorC\Screenshots\ge66"
os.makedirs(out_dir, exist_ok=True)

# Find a real street curb lamp on Salzstrasse or Schlossstrasse
curb_pt = None
for target_lbl in ("HISM_SM_Strassenlaterne_Salzstrasse", "HISM_SM_Strassenlaterne_Schlossstrasse"):
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == target_lbl:
            comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
            if comps and comps[0].get_instance_count() > 0:
                idx = min(5, comps[0].get_instance_count() - 1)
                tf = comps[0].get_instance_transform(idx, world_space=True)
                curb_pt = tf.translation
                fwd = tf.rotation.rotator().get_forward_vector()
                print("STREET_CURB_LAMP:", target_lbl, idx, curb_pt, "fwd=", fwd)
                break
    if curb_pt:
        break

# Find a Netto or Schlossschule landmark for great roof + street overview
school_pt = unreal.Vector(-15500.0, -7500.0, 1600.0)
for a in EAS.get_all_level_actors():
    if a.get_actor_label() == "SM_Landmark_Schlossschule":
        school_pt = a.get_actor_location()
        print("SCHLOSSSCHULE:", school_pt)
        break

rt = unreal.RenderingLibrary.create_render_target2d(
    world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8
)

# Frame curb_pt from street side (looking toward curb + sidewalk)
shots = [
    # 0: Close-up of Granite Curb + Sidewalk + Road edge on Salzstrasse
    ("01_bordstein_nah.png",
     unreal.Vector(curb_pt.x + 260.0, curb_pt.y - 240.0, curb_pt.z + 95.0),
     unreal.Vector(curb_pt.x - 10.0, curb_pt.y + 40.0, curb_pt.z + 10.0)),
    # 1: Street + Curbs + Sidewalks + Thick-Snow Roofs
    ("02_strasse_daecher_schnee.png",
     unreal.Vector(curb_pt.x - 1100.0, curb_pt.y - 1100.0, curb_pt.z + 820.0),
     unreal.Vector(curb_pt.x + 400.0, curb_pt.y + 400.0, curb_pt.z + 320.0)),
    # 2: Park Meadows + Slopes + Roofs (Schlossteichpark / Schlossberg)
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
cap_comp.set_editor_property("fov_angle", 60.0)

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
