
import unreal, json, os

LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
RL = unreal.RenderingLibrary
world = UES.get_editor_world()

out_dir = r"D:\SektorC\Screenshots\ge68"
os.makedirs(out_dir, exist_ok=True)
cams = json.load(open(r"D:\SektorC\Scripts\ge68\shot_cams.json"))

for name, c in cams.items():
    cam_loc = unreal.Vector(*c["loc"])
    tgt_loc = unreal.Vector(*c["target"])
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, tgt_loc)
    rt = RL.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    cap_actor = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc, rot)
    comp = cap_actor.capture_component2d
    comp.set_editor_property("texture_target", rt)
    comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    comp.set_editor_property("capture_every_frame", False)
    comp.set_editor_property("capture_on_movement", False)
    comp.set_editor_property("fov_angle", 68.0)
    comp.capture_scene()
    RL.export_render_target(world, rt, out_dir, name + ".png")
    cap_actor.destroy_actor()
    print("CAPTURED BEFORE:", name + ".png")
