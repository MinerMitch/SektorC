import sys, time, os
sys.path.insert(0, r"D:\Epic Games\UE_5.9\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as re

remote = re.RemoteExecution()
remote.start()
found = None
for _ in range(15):
    if remote.remote_nodes:
        found = remote.remote_nodes[0]
        break
    time.sleep(0.5)
remote.open_command_connection(found['node_id'])

ue_code = r"""
import unreal, math

# Save any remaining dirty packages cleanly
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.save_current_level()

# Check car location to verify framing
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
car_loc = None
for a in eas.get_all_level_actors():
    if "Auto_Salzstrasse" in a.get_actor_label() or "BP_Auto" in a.get_name():
        car_loc = a.get_actor_location()
        print("CAR_FOUND:", a.get_actor_label(), (round(car_loc.x,1), round(car_loc.y,1), round(car_loc.z,1)))
        break

# Position editor viewport camera before Salzstrasse 37 looking toward car, road, opposite buildings & trees
cam_loc = unreal.Vector(-16950.0, -8120.0, 2260.0)
target = unreal.Vector(-16046.0, -7234.0, 2000.0)
if car_loc is not None:
    # Check distance; if car is right around target, keep exact requested angle, else aim toward car
    dx = car_loc.x - target.x
    dy = car_loc.y - target.y
    if math.hypot(dx, dy) > 4000.0:
        cam_loc = unreal.Vector(car_loc.x - 900.0, car_loc.y - 880.0, car_loc.z + 260.0)
        target = unreal.Vector(car_loc.x, car_loc.y, car_loc.z + 80.0)

rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target)
unreal.EditorLevelLibrary.set_level_viewport_camera_info(cam_loc, rot)
print("CAM_SET:", (round(cam_loc.x,1), round(cam_loc.y,1), round(cam_loc.z,1)), "ROT:", (round(rot.pitch,1), round(rot.yaw,1), round(rot.roll,1)))

# Wait a moment for Lumen & streaming to settle, then take high-res screenshot
out_path = r"D:\SektorC\Screenshots\ge42_realistic_preview.png"
task = unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, out_path, camera=None, mask_enabled=False, capture_hdr=False, comparison_tolerance=unreal.ComparisonTolerance.LOW, comparison_notes="")
print("SHOT_REQUESTED:", out_path)
"""

res = remote.run_command(ue_code, exec_mode=re.MODE_EXEC_FILE)
for o in res.get('output', []):
    print(o.get('output', ''), end='')
if not res.get('success', False):
    print("\nERR:", res.get('result'))

remote.close_command_connection()
remote.stop()

# Wait up to 20s for screenshot file to be written
out = r"D:\SektorC\Screenshots\ge42_realistic_preview.png"
for _ in range(20):
    if os.path.isfile(out) and os.path.getsize(out) > 20000:
        print(f"\nSCREENSHOT_OK: {out} ({os.path.getsize(out)//1024} KB)")
        break
    time.sleep(1)
else:
    print("\nSCREENSHOT_NOT_FOUND_AT:", out)
    # Check Saved/Screenshots/WindowsEditor just in case
    sdir = r"D:\SektorC\UnrealProject\SektorC\Saved\Screenshots\WindowsEditor"
    if os.path.isdir(sdir):
        files = sorted([os.path.join(sdir, f) for f in os.listdir(sdir)], key=os.path.getmtime, reverse=True)
        print("RECENT_SAVED_SHOTS:", files[:3])