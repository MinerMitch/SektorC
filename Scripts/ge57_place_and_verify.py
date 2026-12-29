import csv
import unreal

actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eal = unreal.EditorAssetLibrary

existing = [a for a in actor_sub.get_all_level_actors() if a.get_class().get_name() == "SektorCDayNightManager"]
assert existing, "SektorCDayNightManager not found!"
mgr = existing[0]

sun_actor = None
for a in actor_sub.get_all_level_actors():
    if isinstance(a, unreal.DirectionalLight) and a.get_actor_label() == "SC_Sonne":
        sun_actor = a
        break

print("=== ASTRONOMICAL VERIFICATION (Chemnitz 50.83N 12.92E, DayOfYear=355) ===")
print(f"StreetLampPositions bound: {len(mgr.get_editor_property('StreetLampPositions'))}")
print(f"DayNightMPC bound: {mgr.get_editor_property('DayNightMPC').get_path_name()}")

test_times = [
    ("08:15 Morgen", 8.25),
    ("12:10 Wintermittag", 12.167),
    ("12:30 Mittag", 12.50),
    ("15:00 Startzeit", 15.00),
    ("16:05 Sonnenuntergang", 16.083),
    ("16:30 Blaue Stunde", 16.50),
    ("22:00 Nacht", 22.00),
]

for label, hrs in test_times:
    mgr.call_method("SetTimeOfDay", (hrs,))
    elev = mgr.get_editor_property("CurrentSunElevationDeg")
    az = mgr.get_editor_property("CurrentSunAzimuthDeg")
    nf = mgr.get_editor_property("CurrentNightFactor")
    sun_info = ""
    if sun_actor:
        sr = sun_actor.get_actor_rotation()
        sc = sun_actor.light_component
        sun_info = f" | SC_Sonne rot=({sr.pitch:.1f},{sr.yaw:.1f}) int={sc.intensity:.2f} temp={sc.temperature:.0f}K"
    moon_comp = mgr.get_editor_property("MoonLightComponent")
    moon_int = moon_comp.intensity if moon_comp else -1.0
    print(f"  {label:22s} ({hrs:6.3f}h) -> Elev={elev:+6.2f} deg | Az={az:6.2f} deg | NightFactor={nf:.3f} | Moon={moon_int:.3f} lux{sun_info}")

# Reset to StartTimeHours (15:00 winter afternoon) for editor & PIE launch
mgr.call_method("SetTimeOfDay", (15.0,))
print("\nReset TimeOfDayHours to 15.00 (15:00 winter afternoon).")

# Verify HISM glass materials are assigned
print("\n=== HISM STREET LAMP MATERIALS ===")
for a in actor_sub.get_all_level_actors():
    if "HISM_SM_Strassenlaterne" in a.get_actor_label():
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            mats = [c.get_material(i).get_name() if c.get_material(i) else "None" for i in range(c.get_num_materials())]
            print(f"  HISM {a.get_actor_label()} ({c.get_instance_count()}x): {mats}")

# Save L_Schlossberg
saved = level_sub.save_current_level()
print("\nSAVE_CURRENT_LEVEL:", saved)
