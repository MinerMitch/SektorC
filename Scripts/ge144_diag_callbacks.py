
import unreal, gc, sys, types
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
main = sys.modules["__main__"]
g = main.__dict__
st = g.get("state")
print("GLOBAL_STATE", repr(st)[:400])
for name in ["on_tick","tick","finish","done","les","ues"]:
    o = g.get(name)
    print("GLOBAL", name, type(o).__name__, getattr(getattr(o, "__code__", None), "co_firstlineno", None), getattr(o, "__name__", None))
seen = set()
for o in gc.get_objects():
    if isinstance(o, types.FunctionType) and o.__name__ in ("tick","on_tick","finish","done"):
        c = o.__code__
        key = (o.__name__, c.co_firstlineno, id(o))
        if key in seen: continue
        seen.add(key)
        gl = o.__globals__
        s = gl.get("state")
        print("FUNC", o.__name__, "file", c.co_filename, "firstline", c.co_firstlineno, "globals_is_main", gl is g, "state", repr(s)[:300])
print("NFUNCS", len(seen))
