import unreal, json, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
print("pie", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
inner = json.load(open(r"D:\SektorC\FixPass_GE117\snapped_inner_route.json"))
pts = [(p["x"], p["y"], p["z"]) for p in inner]
# resample every 500 cm
res = [pts[0]]
for i in range(1, len(pts)):
    ax, ay, az = res[-1]; bx, by, bz = pts[i]
    L = math.hypot(bx-ax, by-ay)
    n = max(1, int(L // 500))
    for k in range(1, n+1):
        t = k / n
        res.append((ax+(bx-ax)*t, ay+(by-ay)*t, az+(bz-az)*t))
def trace(x, y, z):
    hs = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x, y, z+600), unreal.Vector(x, y, z-800), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out = []
    for h in hs or []:
        t = h.to_tuple(); out.append((round(t[4].z,1), (t[9].get_actor_label() if t[9] else "?")[:28]))
    return out
prev = None
s = 0.0
issues = []
for i, (x, y, z) in enumerate(res):
    if i: s += math.hypot(x-res[i-1][0], y-res[i-1][1])
    hs = trace(x, y, z)
    top = hs[0] if hs else None
    flag = ""
    if top is None: flag = "NOHIT"
    else:
        if prev is not None and abs(top[0]-prev) > 40: flag += " STEP%.0f" % (top[0]-prev)
        if abs(top[0]-z) > 60: flag += " DZ%.0f" % (top[0]-z)
        if any(k in top[1] for k in ["Landscape", "Terrain", "Gelaende", "Gebaeude", "Tree", "Baum", "Wall", "Mauer"]): flag += " SURF"
        prev = top[0]
    if flag:
        issues.append((round(s/100), round(x), round(y), round(z), hs[:3], flag))
print("samples", len(res), "len_m", round(s/100), "issues", len(issues))
for it in issues: print(it)
