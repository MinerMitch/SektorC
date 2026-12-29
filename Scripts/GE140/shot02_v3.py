
import unreal, os

os.makedirs("D:/SektorC/Scripts/GE140/shots", exist_ok=True)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print("IN_PIE:", les.is_in_play_in_editor(), "GAMEWORLD:", w.get_path_name() if w else None)
assert w, "Game world not active!"

# Set 13:30 daylight
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label() == "SektorC_DayNightManager" or "DayNight" in a.get_class().get_name():
        try:
            a.set_time_of_day(13.5)
            print("TIME:", a.get_formatted_time_string())
        except Exception as e:
            print("TIMEERR:", e)

pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("PAWN:", pawn.get_actor_label(), pawn.get_class().get_name(), pawn.get_actor_location(), pawn.get_actor_rotation())

# Inspect all SkeletalMesh & Groom components and check materials
bad_mats = []
for comp in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
    sm = comp.get_editor_property("skeletal_mesh_asset")
    ai = comp.get_anim_instance()
    vis = comp.is_visible()
    hid = comp.get_editor_property("hidden_in_game")
    mats = [comp.get_material(i).get_path_name() if comp.get_material(i) else "None" for i in range(comp.get_num_materials())]
    for m in mats:
        if "WorldGridMaterial" in m or m == "None":
            bad_mats.append((comp.get_name(), m))
    print(f"  Skel {comp.get_name()}: mesh={sm.get_name() if sm else None}, animInst={type(ai).__name__ if ai else None}, vis={vis}, hiddenInGame={hid}, mats={len(mats)}")

for comp in pawn.get_components_by_class(unreal.GroomComponent):
    ga = comp.get_editor_property("groom_asset")
    ba = comp.get_editor_property("binding_asset")
    print(f"  Groom {comp.get_name()}: asset={ga.get_name() if ga else None}, binding={ba.get_name() if ba else None}, vis={comp.is_visible()}")

print("BAD_MATS:", bad_mats)

# Take shot 02 (normal 3rd-person player view behind m_002 looking at Sachsenring cars)
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/02_m002_spieler_sachsenring.png")
print("SHOT_02_REQUESTED")
