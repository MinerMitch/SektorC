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

res = remote.run_command(r"""
import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
cam_loc = unreal.Vector(-16950.0, -8120.0, 2260.0)
target = unreal.Vector(-16046.0, -7234.0, 2000.0)
rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target)
ues.set_level_viewport_camera_info(cam_loc, rot)
unreal.SystemLibrary.execute_console_command(world, 'HighResShot 1280x720 filename="D:/SektorC/Screenshots/ge42_realistic_preview.png"')
print("HIGHRESSHOT_SENT")
""", exec_mode=re.MODE_EXEC_FILE)
for o in res.get('output', []):
    print(o.get('output', ''), end='')
remote.close_command_connection()
remote.stop()

out = r"D:\SektorC\Screenshots\ge42_realistic_preview.png"
for _ in range(12):
    if os.path.isfile(out) and os.path.getsize(out) > 20000:
        print(f"SHOT_WRITTEN: {os.path.getsize(out)//1024} KB")
        break
    time.sleep(0.8)
else:
    sdir = r"D:\SektorC\UnrealProject\SektorC\Saved\Screenshots\WindowsEditor"
    if os.path.isdir(sdir):
        files = sorted([os.path.join(sdir, f) for f in os.listdir(sdir) if f.endswith('.png')], key=os.path.getmtime, reverse=True)
        if files:
            import shutil
            shutil.copy2(files[0], out)
            print(f"COPIED_FROM_SAVED: {files[0]} -> {out} ({os.path.getsize(out)//1024} KB)")