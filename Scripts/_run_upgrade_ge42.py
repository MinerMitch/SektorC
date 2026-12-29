import sys, time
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

with open(r"D:\SektorC\Scripts\upgrade_realistic_ge42.py", "r", encoding="utf-8") as f:
    code = f.read()

res = remote.run_command(code, exec_mode=re.MODE_EXEC_FILE)
for o in res.get('output', []):
    print(o.get('output', ''), end='')
if not res.get('success', False):
    print("\nREMOTE_ERR:", res.get('result'))
remote.close_command_connection()
remote.stop()