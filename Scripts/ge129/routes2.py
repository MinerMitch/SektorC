
import unreal, json, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
def load_inner():
    inner = json.load(open(r"D:\SektorC\FixPass_GE117\snapped_inner_route.json"))
    return [(p["x"], p["y"], p["z"]) for p in inner]
def load_b95():
    d = json.load(open(r"D:\SektorC\FixPass_GE116\b95_smoothed.json"))
    if isinstance(d, dict):
        for k,v in d.items():
            if isinstance(v, list): d = v; break
    out=[]
    for p in d:
        if isinstance(p, dict): out.append((p.get("x"), p.get("y"), p.get("z")))
        else: out.append((p[0], p[1], p[2] if len(p)>2 else 0))
    return out
def load_a72():
    d = json.load(open(r"D:\SektorC\A72_Extended_16km\a72_16km_meta.json"))
    c = d["centerline_100m"]
    # meters; blender y flip? check
    return [(p[0]*100, p[1]*100, p[2]*100) for p in c]
for name, f in [("inner", load_inner), ("b95", load_b95), ("a72", load_a72)]:
    try:
        p = f(); print(name, len(p), p[0], p[len(p)//2], p[-1])
    except Exception as e:
        print(name, "ERR", e)
