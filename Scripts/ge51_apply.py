
import unreal, json, math

sm_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
eal = unreal.EditorAssetLibrary

# Check exact SphylElem class name in UE 5.9 Python
SphylCls = getattr(unreal, "KSphylElem", None) or getattr(unreal, "SphylElem", None)
print("SPHYL_CLS:", SphylCls)

# (asset_path, cx, cy, r_cm, z_top_cm)  -- None for r_cm means 0 collisions (bush)
SPECS = [
    # 12 Summer Foliage Meshes (/Game/SektorC/Foliage/Sommer/)
    ("/Game/SektorC/Foliage/Sommer/SM_Baum_Birke_Sommer",         -2.2,  -6.5, 16.0, 300.0),
    ("/Game/SektorC/Foliage/Sommer/SM_Baum_Jung_Klein_Sommer",    -5.5,  -0.7, 10.0, 220.0),
    ("/Game/SektorC/Foliage/Sommer/SM_Baum_Kastanie_Sommer",      -7.8,  +9.4, 32.0, 340.0),
    ("/Game/SektorC/Foliage/Sommer/SM_Baum_Kiefer_Sommer",       +11.9,  +1.1, 25.0, 360.0),
    ("/Game/SektorC/Foliage/Sommer/SM_Baum_Laub_Gross_Sommer",   +10.2,  +1.0, 25.0, 340.0),
    ("/Game/SektorC/Foliage/Sommer/SM_Baum_Laub_Schlank_Sommer",  +6.6,  -4.7, 18.0, 340.0),
    ("/Game/SektorC/Foliage/Sommer/SM_Baum_Linde_Sommer",         +0.7, -11.1, 25.0, 300.0),
    ("/Game/SektorC/Foliage/Sommer/SM_Baum_Nadel_Fichte_Sommer",  +1.5,  +0.1, 23.0, 340.0),
    ("/Game/SektorC/Foliage/Sommer/SM_Baum_Obstbaum_Sommer",      -5.3,  +2.7, 14.0, 220.0),
    ("/Game/SektorC/Foliage/Sommer/SM_Baum_Pappel_Sommer",        +0.4,  +6.8, 25.0, 360.0),
    ("/Game/SektorC/Foliage/Sommer/SM_Baum_Weide_Sommer",        +20.2,  +1.4, 32.0, 300.0),
    ("/Game/SektorC/Foliage/Sommer/SM_Gebuesch_Niedrig_Sommer",    0.0,   0.0, None,   0.0),

    # 6 Streetlight Meshes (/Game/SektorC/Props/)
    ("/Game/SektorC/Props/SM_Strassenlaterne",                      0.0, 0.0,  9.5, 650.0),
    ("/Game/SektorC/Props/SM_Strassenlaterne_Bruehl",               0.0, 0.0, 10.0, 450.0),
    ("/Game/SektorC/Props/SM_Strassenlaterne_Kuechwald",            0.0, 0.0,  7.5, 425.0),
    ("/Game/SektorC/Props/SM_Strassenlaterne_Salzstrasse",          0.0, 0.0,  8.0, 650.0),
    ("/Game/SektorC/Props/SM_Strassenlaterne_Salzstrasse_Ausleger", 0.0, 0.0, 10.0, 800.0),
    ("/Game/SektorC/Props/SM_Strassenlaterne_Schlossstrasse",       0.0, 0.0,  8.8, 675.0),
]

report = []
for path, cx, cy, r_cm, z_top in SPECS:
    sm = unreal.load_asset(path)
    if not sm:
        report.append({"path": path, "err": "NOT_FOUND"})
        continue
    sm.modify()
    sm_sub.remove_collisions(sm)
    bs = sm.get_editor_property("body_setup")
    bs.modify()
    bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
    ag = bs.get_editor_property("agg_geom")
    ag.set_editor_property("box_elems", [])
    ag.set_editor_property("sphere_elems", [])
    ag.set_editor_property("convex_elems", [])
    if r_cm is not None:
        cz = z_top * 0.5
        length = max(10.0, z_top - 2.0 * r_cm)
        elem = SphylCls()
        elem.set_editor_property("center", unreal.Vector(cx, cy, cz))
        elem.set_editor_property("rotation", unreal.Rotator(0.0, 0.0, 0.0))
        elem.set_editor_property("radius", float(r_cm))
        elem.set_editor_property("length", float(length))
        ag.set_editor_property("sphyl_elems", [elem])
    else:
        ag.set_editor_property("sphyl_elems", [])
    bs.set_editor_property("agg_geom", ag)
    # Trigger physics/body rebuild
    if hasattr(bs, "invalidate_physics_data"):
        bs.invalidate_physics_data()
    if hasattr(bs, "create_physics_meshes"):
        bs.create_physics_meshes()
    sm.set_editor_property("body_setup", bs)
    saved = eal.save_loaded_asset(sm, only_if_is_dirty=False)

    # Read back to verify
    bs2 = sm.get_editor_property("body_setup")
    ag2 = bs2.get_editor_property("agg_geom")
    sp2 = list(ag2.get_editor_property("sphyl_elems"))
    ver = []
    for s in sp2:
        c = s.get_editor_property("center")
        ver.append({"c": [round(c.x,1), round(c.y,1), round(c.z,1)], "r": round(s.get_editor_property("radius"),1), "len": round(s.get_editor_property("length"),1)})
    report.append({
        "name": sm.get_name(),
        "saved": saved,
        "flag": str(bs2.get_editor_property("collision_trace_flag")).split(".")[-1].split(":")[0],
        "counts": {
            "box": len(ag2.get_editor_property("box_elems")),
            "sphere": len(ag2.get_editor_property("sphere_elems")),
            "sphyl": len(sp2),
            "convex": len(ag2.get_editor_property("convex_elems")),
        },
        "sphyls": ver,
    })

print("APPLY_JSON_START")
print(json.dumps(report, indent=2))
print("APPLY_JSON_END")
