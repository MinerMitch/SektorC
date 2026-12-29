import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

ignore = []
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if lab not in ("SC_Landscape_Schlossberg", "SM_Strassen_Fahrbahn_v6", "SM_Strassen_Buergersteige_v6"):
        ignore.append(a)

def ground(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(
        world, unreal.Vector(x, y, 2500), unreal.Vector(x, y, -800),
        unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
    best = None
    if hits:
        for h in hits:
            d = h.to_dict()
            actor = d.get("hit_actor")
            if not actor: continue
            lab = actor.get_actor_label()
            if lab in ("SC_Landscape_Schlossberg", "SM_Strassen_Fahrbahn_v6", "SM_Strassen_Buergersteige_v6"):
                z = d["impact_point"].z
                if best is None or z > best[1]:
                    # topmost ground
                    pass
                if best is None:
                    best = (lab, z)
                else:
                    # first hit is highest
                    pass
        if best is None:
            d = hits[0].to_dict()
            best = (d["hit_actor"].get_actor_label() if d.get("hit_actor") else "?", d["impact_point"].z)
    return best

sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
wmd = sm.get_static_mesh_description(0)
verts = {}
for p in wmd.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    for v in wmd.get_polygon_vertices(p):
        if v.id_value in verts: continue
        q = wmd.get_vertex_position(v)
        verts[v.id_value] = (q.x, q.y, q.z)

# sample: vertices with z > 160, check ground
cands = [(i, x, y, z) for i,(x,y,z) in verts.items() if z > 160]
print("cands z>160", len(cands), "total", len(verts))
bad = []
for i,x,y,z in cands:
    g = ground(x, y)
    gz = g[1] if g else None
    if gz is not None and z + 150 > gz - 10:
        bad.append((round(x), round(y), round(z,1), round(gz,1), g[0], round(z+150-gz,1)))
print("would exceed ground+150", len(bad))
for b in sorted(bad, key=lambda t: -t[5])[:40]:
    print(" ", b)

# also check low surface verts raised by 160 vs ground at same xy: if ground is bank, water edge might be on bank
low = [(i,x,y,z) for i,(x,y,z) in verts.items() if z <= 160]
print("low", len(low))
flood = 0
examples = []
step = max(1, len(low)//400)
for i,x,y,z in low[::step]:
    g = ground(x, y)
    if not g: continue
    if z + 160 > g[1] + 5 and g[1] > 200:
        flood += 1
        if len(examples) < 25:
            examples.append((round(x), round(y), round(z,1), round(g[1],1), g[0]))
print("sampled low that would sit above high ground", flood, "of", len(low[::step]))
for e in examples:
    print(" ", e)
