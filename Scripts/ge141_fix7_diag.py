import unreal, math

m = unreal.load_asset('/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141')
print("MAT_PROPS:",
      "blend=", m.get_editor_property('blend_mode'),
      "tlm=", m.get_editor_property('translucency_lighting_mode'),
      "refr=", m.get_editor_property('refraction_method'),
      "two_sided=", m.get_editor_property('two_sided'))

sm = unreal.load_asset('/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143')
md = sm.get_static_mesh_description(0)
for gid in [0, 1]:
    polys = list(md.get_polygon_group_polygons(unreal.PolygonGroupID(gid)))
    bridge_cnt = 0
    z_min, z_max = 99999, -99999
    non_flat = 0
    samples = []
    for p in polys:
        pts = [md.get_vertex_position(v) for v in md.get_polygon_vertices(p)]
        if any(27700 <= q.x <= 28400 and -3800 <= q.y <= -2800 for q in pts):
            bridge_cnt += 1
            zs = [q.z for q in pts]
            z_min = min(z_min, min(zs)); z_max = max(z_max, max(zs))
            if max(zs) - min(zs) > 2.0:
                non_flat += 1
                if len(samples) < 5:
                    samples.append([(round(q.x), round(q.y), round(q.z,1)) for q in pts])
    print(f"GROUP[{gid}]: total={len(polys)}, near_bridge={bridge_cnt}, z={z_min:.1f}..{z_max:.1f}, non_flat(>2cm)={non_flat}")
    for s in samples:
        print("  NONFLAT:", s)

# Also check if there are ANY OTHER StaticMeshActors with 'Wasser' or 'Fluss' or 'River' or 'Bridge' near (28000, -3300)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.StaticMeshActor):
        orig, ext = a.get_actor_bounds(False)
        if abs(orig.x - 28000) < ext.x + 600 and abs(orig.y - (-3300)) < ext.y + 600:
            lbl = a.get_actor_label()
            if 'Baum' not in lbl and 'Strauch' not in lbl and 'Gras' not in lbl and 'Laterne' not in lbl:
                print(f"  OVERLAP_ACTOR: {lbl} | orig=({orig.x:.0f},{orig.y:.0f},{orig.z:.0f}) ext=({ext.x:.0f},{ext.y:.0f},{ext.z:.0f})")
