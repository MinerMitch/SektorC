
import unreal, json, math

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ed_w = ues.get_editor_world()
gw = ues.get_game_world()
w = ed_w or gw
print("ED_WORLD:", ed_w, "GAME_WORLD:", gw)

# Check if we can save a single asset now (in case PIE ended)
eal = unreal.EditorAssetLibrary
test_save = eal.save_asset("/Game/SektorC/Props/SM_Strassenlaterne", only_if_is_dirty=False)
print("TEST_SAVE_NOW:", test_save)

def trace_target(world, center_loc, radius_expected, offset_clear, z_off=100.0):
    """Horizontal trace at Z+z_off through center (should HIT) and offset_clear away (should MISS)"""
    # Center trace: from (-300, 0) to (+300, 0) through center
    p_hit_a = unreal.Vector(center_loc.x - 300.0, center_loc.y, center_loc.z + z_off)
    p_hit_b = unreal.Vector(center_loc.x + 300.0, center_loc.y, center_loc.z + z_off)
    h_center = unreal.SystemLibrary.line_trace_single(
        world, p_hit_a, p_hit_b,
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [],
        unreal.DrawDebugTrace.NONE, True
    )
    # Offset trace: shifted in Y by offset_clear
    p_off_a = unreal.Vector(center_loc.x - 300.0, center_loc.y + offset_clear, center_loc.z + z_off)
    p_off_b = unreal.Vector(center_loc.x + 300.0, center_loc.y + offset_clear, center_loc.z + z_off)
    h_off = unreal.SystemLibrary.line_trace_single(
        world, p_off_a, p_off_b,
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [],
        unreal.DrawDebugTrace.NONE, True
    )
    def fmt(h):
        if not h: return {"hit": False}
        t = h.to_tuple()
        # (blocking_hit, initial_overlap, time, distance, location, impact_point, normal, impact_normal, phys_mat, hit_actor, hit_comp, ...)
        hit_actor = t[9].get_actor_label() if t[9] else None
        hit_comp = t[10].get_name() if t[10] else None
        loc = t[5]
        return {"hit": bool(t[0]), "actor": hit_actor, "comp": hit_comp, "dist_from_center": round(math.hypot(loc.x - center_loc.x, loc.y - center_loc.y), 1)}
    return {"center": fmt(h_center), "offset_" + str(int(offset_clear)) + "cm": fmt(h_off)}

actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
results = []
wanted = {
    "HISM_SM_Baum_Birke_Sommer": (16.0, 45.0, (-2.2, -6.5)),
    "HISM_SM_Baum_Laub_Gross_Sommer": (25.0, 45.0, (10.2, 1.0)),
    "HISM_SM_Baum_Laub_Schlank_Sommer": (18.0, 45.0, (6.6, -4.7)),
    "HISM_SM_Baum_Nadel_Fichte_Sommer": (23.0, 45.0, (1.5, 0.1)),
    "HISM_SM_Baum_Jung_Klein_Sommer": (10.0, 45.0, (-5.5, -0.7)),
    "HISM_SM_Gebuesch_Niedrig_Sommer": (0.0, 45.0, (0.0, 0.0)),
    "HISM_SM_Strassenlaterne": (9.5, 25.0, (0.0, 0.0)),
    "HISM_SM_Strassenlaterne_Kuechwald": (7.5, 25.0, (0.0, 0.0)),
    "HISM_SM_Strassenlaterne_Salzstrasse": (8.0, 25.0, (0.0, 0.0)),
    "HISM_SM_Strassenlaterne_Salzstrasse_Ausleger": (10.0, 25.0, (0.0, 0.0)),
    "HISM_SM_Strassenlaterne_Schlossstrasse": (8.8, 25.0, (0.0, 0.0)),
}

for a in actors:
    lbl = a.get_actor_label()
    if lbl not in wanted: continue
    r_exp, off_clr, (lcx, lcy) = wanted[lbl]
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        cnt = c.get_instance_count()
        if cnt == 0: continue
        # Pick an instance with scale close to 1.0
        best_i = 0
        best_diff = 999.0
        for i in range(min(cnt, 200)):
            t = c.get_instance_transform(i, world_space=True)
            diff = abs(t.scale3d.x - 1.0)
            if diff < best_diff:
                best_diff = diff
                best_i = i
        t = c.get_instance_transform(best_i, world_space=True)
        # Transform local trunk center (lcx, lcy, 0) into world space
        trunk_world = t.transform_location(unreal.Vector(lcx, lcy, 0.0))
        tr = trace_target(w, trunk_world, r_exp * t.scale3d.x, off_clr)
        results.append({
            "actor": lbl, "inst": best_i,
            "scale": [round(t.scale3d.x,2), round(t.scale3d.y,2), round(t.scale3d.z,2)],
            "world_r_cm": round(r_exp * t.scale3d.x, 1),
            "trace": tr
        })

print("TRACE_JSON_START")
print(json.dumps(results, indent=2))
print("TRACE_JSON_END")
