
import unreal, json, math

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

ed_w = ues.get_editor_world()
gw = ues.get_game_world()
w = ed_w or gw
is_pie = (ed_w is None and gw is not None)

# 1. Clean trace on Birke (-80..+80cm)
actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
birke_res = None
for a in actors:
    if a.get_actor_label() != "HISM_SM_Baum_Birke_Sommer": continue
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        for i in range(min(c.get_instance_count(), 200)):
            t = c.get_instance_transform(i, world_space=True)
            if 0.95 <= t.scale3d.x <= 1.05:
                trunk_world = t.transform_location(unreal.Vector(-2.2, -6.5, 0.0))
                pa = unreal.Vector(trunk_world.x - 80.0, trunk_world.y, trunk_world.z + 100.0)
                pb = unreal.Vector(trunk_world.x + 80.0, trunk_world.y, trunk_world.z + 100.0)
                hc = unreal.SystemLibrary.line_trace_single(w, pa, pb, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
                poa = unreal.Vector(trunk_world.x - 80.0, trunk_world.y + 45.0, trunk_world.z + 100.0)
                pob = unreal.Vector(trunk_world.x + 80.0, trunk_world.y + 45.0, trunk_world.z + 100.0)
                ho = unreal.SystemLibrary.line_trace_single(w, poa, pob, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
                def fmt(h):
                    if not h: return {"hit": False}
                    tp = h.to_tuple()
                    loc = tp[5]
                    return {"hit": bool(tp[0]), "actor": tp[9].get_actor_label() if tp[9] else None, "dist": round(math.hypot(loc.x - trunk_world.x, loc.y - trunk_world.y), 1)}
                birke_res = {"inst": i, "scale_x": round(t.scale3d.x,2), "center": fmt(hc), "offset_45cm": fmt(ho)}
                if birke_res["center"].get("actor") == "HISM_SM_Baum_Birke_Sommer":
                    break

# 2. Try saving all 18 assets (if PIE is off, this succeeds; if PIE is on, report honestly)
PATHS = [
    "/Game/SektorC/Foliage/Sommer/SM_Baum_Birke_Sommer",
    "/Game/SektorC/Foliage/Sommer/SM_Baum_Jung_Klein_Sommer",
    "/Game/SektorC/Foliage/Sommer/SM_Baum_Kastanie_Sommer",
    "/Game/SektorC/Foliage/Sommer/SM_Baum_Kiefer_Sommer",
    "/Game/SektorC/Foliage/Sommer/SM_Baum_Laub_Gross_Sommer",
    "/Game/SektorC/Foliage/Sommer/SM_Baum_Laub_Schlank_Sommer",
    "/Game/SektorC/Foliage/Sommer/SM_Baum_Linde_Sommer",
    "/Game/SektorC/Foliage/Sommer/SM_Baum_Nadel_Fichte_Sommer",
    "/Game/SektorC/Foliage/Sommer/SM_Baum_Obstbaum_Sommer",
    "/Game/SektorC/Foliage/Sommer/SM_Baum_Pappel_Sommer",
    "/Game/SektorC/Foliage/Sommer/SM_Baum_Weide_Sommer",
    "/Game/SektorC/Foliage/Sommer/SM_Gebuesch_Niedrig_Sommer",
    "/Game/SektorC/Props/SM_Strassenlaterne",
    "/Game/SektorC/Props/SM_Strassenlaterne_Bruehl",
    "/Game/SektorC/Props/SM_Strassenlaterne_Kuechwald",
    "/Game/SektorC/Props/SM_Strassenlaterne_Salzstrasse",
    "/Game/SektorC/Props/SM_Strassenlaterne_Salzstrasse_Ausleger",
    "/Game/SektorC/Props/SM_Strassenlaterne_Schlossstrasse",
]

saved_cnt = 0
if not is_pie:
    for p in PATHS:
        if eal.save_asset(p, only_if_is_dirty=False):
            saved_cnt += 1
    lvl_saved = les.save_current_level()
else:
    lvl_saved = False

print("VERIFY_JSON:" + json.dumps({
    "is_pie": is_pie,
    "birke": birke_res,
    "saved_assets": saved_cnt,
    "total_assets": len(PATHS),
    "level_saved": lvl_saved,
}, indent=2))
