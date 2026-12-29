
import unreal, json

EAL = unreal.EditorAssetLibrary
SML = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ELL = unreal.EditorLevelLibrary

meshes = []
for a in sorted(EAL.list_assets("/Game/SektorC/Foliage/Winter", recursive=False)):
    sm = EAL.load_asset(a)
    if not isinstance(sm, unreal.StaticMesh):
        continue
    b = sm.get_bounding_box()
    bs = sm.get_editor_property("body_setup")
    caps = len(bs.get_editor_property("agg_geom").get_editor_property("sphyl_elems")) if bs else 0
    tflag = str(bs.get_editor_property("collision_trace_flag")) if bs else "None"
    mats = [f"{ms.material_slot_name}->{ms.material_interface.get_name() if ms.material_interface else 'NONE'}" for ms in sm.static_materials]
    meshes.append({
        "name": sm.get_name(),
        "tris": sm.get_num_triangles(0),
        "verts": SML.get_number_verts(sm, 0),
        "nanite": bool(sm.get_editor_property("nanite_settings").get_editor_property("enabled")),
        "z": [round(b.min.z, 1), round(b.max.z, 1)],
        "xy": [round(b.max.x - b.min.x, 1), round(b.max.y - b.min.y, 1)],
        "caps": caps,
        "tflag": tflag,
        "mats": mats,
    })

hisams = []
fichte_pts = []
laub_pts = []
birke_pts = []

for act in EAS.get_all_level_actors():
    for c in act.get_components_by_class(unreal.InstancedStaticMeshComponent):
        sm = c.get_editor_property("static_mesh")
        if sm and sm.get_name().endswith("_Winter") and ("Baum" in sm.get_name() or "Gebuesch" in sm.get_name()):
            c.modify()
            c.set_static_mesh(sm)
            cnt = c.get_instance_count()
            hisams.append({
                "actor": act.get_actor_label(),
                "mesh": sm.get_name(),
                "tris": sm.get_num_triangles(0),
                "instances": cnt,
                "coll": str(c.get_collision_profile_name()),
            })
            # Sample a few instance world positions to find a great close-up spot with Fichte + Laub/Birke together
            if sm.get_name() == "SM_Baum_Nadel_Fichte_Winter":
                for i in range(0, cnt, max(1, cnt // 80)):
                    t = c.get_instance_transform(i, True)
                    fichte_pts.append([round(t.translation.x, 1), round(t.translation.y, 1), round(t.translation.z, 1)])
            elif sm.get_name() == "SM_Baum_Birke_Winter":
                for i in range(0, cnt, max(1, cnt // 80)):
                    t = c.get_instance_transform(i, True)
                    birke_pts.append([round(t.translation.x, 1), round(t.translation.y, 1), round(t.translation.z, 1)])
            elif sm.get_name() == "SM_Baum_Laub_Gross_Winter":
                for i in range(0, cnt, max(1, cnt // 80)):
                    t = c.get_instance_transform(i, True)
                    laub_pts.append([round(t.translation.x, 1), round(t.translation.y, 1), round(t.translation.z, 1)])

# Find a close pair of Fichte + Birke/Laub_Gross near center of map
best_pair = None
best_score = 1e12
for fp in fichte_pts:
    for lp in (birke_pts + laub_pts):
        dx = fp[0] - lp[0]
        dy = fp[1] - lp[1]
        d = (dx*dx + dy*dy) ** 0.5
        if 450 < d < 1200:
            # Prefer near map center
            center_dist = (fp[0]*fp[0] + fp[1]*fp[1]) ** 0.5
            score = center_dist + abs(d - 750) * 4.0
            if score < best_score:
                best_score = score
                best_pair = {"fichte": fp, "decid": lp, "dist": round(d, 1)}

ELL.save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_after = len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()) + len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())

print("VERIFY_START")
print(json.dumps({
    "meshes": meshes,
    "hisams": hisams,
    "total_instances": sum(h["instances"] for h in hisams),
    "dirty_after": dirty_after,
    "best_pair": best_pair,
}, indent=2))
print("VERIFY_END")

