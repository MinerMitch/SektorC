import unreal, math

sm = unreal.load_asset('/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143')
md = sm.get_static_mesh_description(0)

up_polys = 0
side_polys = 0
down_polys = 0
zs = []
bridge_polys = []

for p in md.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    vs = list(md.get_polygon_vertices(p))
    pts = [md.get_vertex_position(v) for v in vs]
    if any(27600 <= q.x <= 28600 and -4000 <= q.y <= -2800 for q in pts):
        # Compute face normal
        e1 = pts[1] - pts[0]
        e2 = pts[2] - pts[0]
        nx = e1.y * e2.z - e1.z * e2.y
        ny = e1.z * e2.x - e1.x * e2.z
        nz = e1.x * e2.y - e1.y * e2.x
        L = math.sqrt(nx*nx + ny*ny + nz*nz)
        nz_n = nz / L if L > 1e-6 else 0.0
        if nz_n > 0.7: up_polys += 1
        elif nz_n < -0.7: down_polys += 1
        else: side_polys += 1
        for q in pts:
            zs.append(round(q.z, 1))
        if len(bridge_polys) < 10:
            bridge_polys.append((round(nz_n, 2), [(round(q.x), round(q.y), round(q.z,1)) for q in pts]))

print(f"BRIDGE_SLOT1_POLYS: up={up_polys}, side={side_polys}, down={down_polys}")
print(f"BRIDGE_Z_MIN={min(zs) if zs else None}, MAX={max(zs) if zs else None}, UNIQUE_Z={sorted(set(zs))[:20]}")
for bp in bridge_polys:
    print("  POLY:", bp)

# Also check if there are OTHER meshes/actors in the river at X=27600..28600, Y=-3900..-2900!
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
print("=== OTHER ACTORS NEAR RIVER BRIDGE ===")
for a in eas.get_all_level_actors():
    loc = a.get_actor_location()
    if 26500 <= loc.x <= 29500 and -4800 <= loc.y <= -2000:
        lbl = a.get_actor_label()
        if 'Baum' not in lbl and 'Lampe' not in lbl and 'Laterne' not in lbl:
            print(f"  {lbl} ({a.get_class().get_name()}) @ ({loc.x:.0f}, {loc.y:.0f}, {loc.z:.0f})")
