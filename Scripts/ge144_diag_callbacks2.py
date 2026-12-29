
import unreal, gc, sys, types, inspect
funcs = []
for o in gc.get_objects():
    if isinstance(o, types.FunctionType) and o.__code__.co_filename == "<string>" and o.__name__ in ("tick","on_tick","finish","done"):
        funcs.append(o)
groups = {}
for f in funcs:
    groups.setdefault(id(f.__globals__), []).append(f)
for gid, fs in groups.items():
    gl = fs[0].__globals__
    print("=== GLOBALS", gid, "names:", sorted(k for k in gl.keys() if not k.startswith("__")))
    st = gl.get("state")
    if isinstance(st, dict):
        print("  state keys", list(st.keys()), "step", st.get("step"), "phase", st.get("phase"), "handle", st.get("handle"), "h", st.get("h"), "loglen", len(st.get("log", [])))
        print("  log tail", repr(st.get("log", [])[-4:])[:600])
    for f in fs:
        print("  FUNC", f.__name__, "id", id(f), "first", f.__code__.co_firstlineno)
        try:
            src = inspect.getsource(f)
        except Exception as e:
            src = "nosrc " + str(e)
        print(src[:1800])
        refs = gc.get_referrers(f)
        print("  REFERRERS", [type(r).__name__ for r in refs])
        for r in refs:
            if isinstance(r, dict):
                keys = [k for k,v in r.items() if v is f]
                print("    dict keys", keys[:10], "is_globals", r is gl)
            elif isinstance(r, (list, tuple)):
                print("    seq len", len(r), "types", [type(x).__name__ for x in r][:8])
