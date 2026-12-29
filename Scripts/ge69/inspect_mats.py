
import unreal, json

# 1. List all 6 building actors and any other StaticMeshActors with >1 material or matching Gebaeude/Kirche/Schloss/Landmark
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
print("=== BUILDING / LANDMARK ACTORS ===")
for a in actors:
    if isinstance(a, unreal.StaticMeshActor):
        smc = a.static_mesh_component
        sm = smc.static_mesh if smc else None
        sm_name = sm.get_name() if sm else "None"
        if any(k in sm_name for k in ["Gebaeude", "Landmark", "Schlossschule", "Netto", "Kirche", "Haus", "Schloss"]):
            b = a.get_actor_bounds(False)
            print(f"  {a.get_actor_label()} | mesh={sm.get_path_name()} | slots={smc.get_num_materials()} | origin=({b[0].x:.0f},{b[0].y:.0f},{b[0].z:.0f}) ext=({b[1].x:.0f},{b[1].y:.0f},{b[1].z:.0f})")

# 2. Inspect parent materials & parameters of Road, Facade, Sockel, Window
def inspect_mi(path):
    m = unreal.load_asset(path)
    if not m:
        print("MISSING:", path)
        return
    cls = m.get_class().get_name()
    if isinstance(m, unreal.MaterialInstance):
        parent = m.get_editor_property("parent")
        sp = [(str(p.parameter_info.name), round(p.parameter_value, 4)) for p in m.get_editor_property("scalar_parameter_values")]
        vp = [(str(p.parameter_info.name), (round(p.parameter_value.r,3), round(p.parameter_value.g,3), round(p.parameter_value.b,3), round(p.parameter_value.a,3))) for p in m.get_editor_property("vector_parameter_values")]
        tp = [(str(p.parameter_info.name), p.parameter_value.get_path_name() if p.parameter_value else None) for p in m.get_editor_property("texture_parameter_values")]
        print(f"MI {path} -> parent={parent.get_path_name() if parent else None}")
        print(f"   scalars={sp}")
        print(f"   vectors={vp}")
        print(f"   textures={tp}")
    else:
        print(f"MAT {path} ({cls})")

for p in [
    "/Game/SektorC/Map/Strassen_v6/Materials/MI_Strassen_v6_Asphalt_Haupt",
    "/Game/SektorC/Map/Strassen_v6/Materials/MI_Strassen_v6_Asphalt_Neben",
    "/Game/SektorC/Map/Strassen_v6/Materials/MI_Strassen_v6_Kopfsteinpflaster",
    "/Game/SektorC/Map/Gebaeude_v6/Materials/MI_Geb6_Sockel_Porphyr",
    "/Game/SektorC/Map/Gebaeude_v6/Materials/MI_Geb6_Sockel_Sandstein",
    "/Game/SektorC/Map/Gebaeude_v6/Materials/MI_Geb6_Putz_Ocker",
    "/Game/SektorC/Map/Landmarks_Schlossberg/Materials/MI_Schule_Rustika",
    "/Game/SektorC/Map/Landmarks_Schlossberg/Materials/MI_Schule_Putz",
    "/Game/SektorC/Map/Landmarks_Schlossberg/Materials/MI_Schule_Glas",
    "/Game/SektorC/Map/Landmarks_Schlossberg/Materials/MI_Netto_Sockel",
    "/Game/SektorC/Map/Landmarks_Schlossberg/Materials/MI_Netto_Putz",
    "/Game/SektorC/Map/Landmarks_Schlossberg/Materials/MI_Netto_Glas",
]:
    inspect_mi(p)

# 3. Inspect DayNightManager properties
for a in actors:
    if a.get_actor_label() == "SektorC_DayNightManager":
        print("=== DayNightManager ===")
        for prop in ["time_of_day", "TimeOfDay", "current_hour", "hour", "sun_light", "sky_light", "mpc_day_night", "night_factor"]:
            try:
                print(f"  {prop} = {a.get_editor_property(prop)}")
            except Exception:
                pass
        print("  dir:", [d for d in dir(a) if not d.startswith("_") and any(k in d.lower() for k in ["time", "hour", "sun", "night", "day", "light", "update", "apply"])])

