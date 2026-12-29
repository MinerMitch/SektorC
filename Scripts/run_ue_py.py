import sys, time
sys.path.insert(0, r"D:\Epic Games\UE_5.9\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as re

def run(code, wait_sec=30):
    remote = re.RemoteExecution()
    remote.start()
    found = None
    deadline = time.time() + wait_sec
    while time.time() < deadline:
        if remote.remote_nodes:
            found = remote.remote_nodes[0]
            break
        time.sleep(0.5)
    if not found:
        remote.stop()
        print("NO_REMOTE_NODE", file=sys.stderr)
        sys.exit(2)
    remote.open_command_connection(found['node_id'])
    try:
        res = remote.run_command(code, exec_mode=re.MODE_EXEC_FILE)
        for o in res.get('output', []):
            print(o.get('output', ''), end='')
        if not res.get('success', False):
            print("\nREMOTE_ERR:", res.get('result'), file=sys.stderr)
            sys.exit(1)
    finally:
        try:
            remote.close_command_connection()
        except Exception:
            pass
        remote.stop()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: run_ue_py.py <script.py | -c code> [wait_sec]")
        sys.exit(1)
    if sys.argv[1] == "-c":
        code = sys.argv[2]
        wait_sec = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    else:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            code = f.read()
        wait_sec = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    run(code, wait_sec)
