import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

# water verts near bridge, group 1 and 0
sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
md = sm.get_static_mesh_description(0)
for gi in range(2):
    polys = md.get_polygon_group_polygons(unreal.PolygonGroupID(gi))
    verts = {}
    for p in polys:
        for v in md.get_polygon_vertices(p):
            if v.id_value in verts: continue
            pos = md.get_vertex_position(v)
            verts[v.id_value] = (pos.x, pos.y, pos.z)
    near = [p for p in verts.values() if math.hypot(p[0]-27858, p[1]+3227) < 1800]
    near.sort(key=lambda p: (round(p[1]/50), p[0]))
    print("G", gi, "near bridge", len(near))
    # print unique z rounded
    from collections import Counter
    print("  z", sorted(Counter(int(round(p[2])) for p in near).items()))

def trace(x, y, z0=2000, z1=-800):
    hits = unreal.SystemLibrary.line_trace_multi(
        world,
        unreal.Vector(x, y, z0),
        unreal.Vector(x, y, z1),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True,
        [],
        unreal.DrawDebugTrace.NONE,
        True,
    )
    out = []
    if hits:
        for h in hits:
            t = h.to_tuple()
            # HitResult tuple: blocking, initial overlap, time, distance, location, impact, normal, impact normal, phys mat, actor, component, ...
            actor = None
            loc = None
            comp = None
            for item in t:
                if isinstance(item, unreal.Actor):
                    actor = item
                elif isinstance(item, unreal.PrimitiveComponent) and comp is None:
                    comp = item
                elif isinstance(item, unreal.Vector) and loc is None:
                    loc = item
            label = actor.get_actor_label() if actor else "?"
            z = loc.z if loc else None
            out.append((label, round(z,1) if z is not None else None, comp.get_name() if comp else ""))
    return out

# Cross section perpendicular to river at pedestrian bridge.
# Bridge yaw 75.37, length along local X. River flow is perpendicular to bridge, so along bridge local Y? 
# Bridge spans across river, so bridge long axis is across the river. River direction is perpendicular to bridge axis.
yaw = math.radians(75.37)
ax = (math.cos(yaw), math.sin(yaw))  # along bridge
px = (-math.sin(yaw), math.cos(yaw))  # across bridge = along river

print("bridge axis", ax, "river dir", px)

# cross section across river: move along perpendicular to river = along bridge axis? 
# River channel cross-section is perpendicular to flow, i.e. along the bridge.
print("=== CROSS along bridge axis (across river) at bridge center ===")
for s in range(-1800, 1801, 100):
    x = 27858 + ax[0]*s
    y = -3227 + ax[1]*s
    hs = trace(x, y)
    print(s, round(x), round(y), hs[:6])

print("=== ALONG river, center ===")
for s in range(-4000, 5001, 400):
    x = 27858 + px[0]*s
    y = -3227 + px[1]*s
    hs = trace(x, y)
    print(s, round(x), round(y), hs[:5])
