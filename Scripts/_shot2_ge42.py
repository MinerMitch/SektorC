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

res1 = remote.run_command(r"""
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
in_pie = les.is_in_play_in_editor()
print("IN_PIE:", in_pie)
if in_pie:
    les.editor_request_end_play()
""", exec_mode=re.MODE_EXEC_FILE)
for o in res1.get('output', []):
    print(o.get('output', ''), end='')

time.sleep(1.5)

res2 = remote.run_command(r"""
import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
cam_loc = unreal.Vector(-16950.0, -8120.0, 2260.0)
target = unreal.Vector(-16046.0, -7234.0, 2000.0)
rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target)
ues.set_level_viewport_camera_info(cam_loc, rot)
out_path = r"D:\SektorC\Screenshots\ge42_realistic_preview.png"
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, out_path)
print("SHOT_2_OK:", out_path)
""", exec_mode=re.MODE_EXEC_FILE)
for o in res2.get('output', []):
    print(o.get('output', ''), end='')

remote.close_command_connection()
remote.stop()

out = r"D:\SektorC\Screenshots\ge42_realistic_preview.png"
time.sleep(3.0)
if os.path.isfile(out):
    print(f"FILE_SIZE: {os.path.getsize(out)//1024} KB")