import unreal
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = ues.get_editor_world()
print("WORLD", w.get_path_name())
print("IN_PIE", les.is_in_play_in_editor())
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = eas.get_all_level_actors()
print("ACTORS", len(acts))
for a in acts:
    if a is None: continue
    cn = a.get_class().get_name()
    label = a.get_actor_label()
    low = (cn + " " + label).lower()
    if isinstance(a, unreal.PlayerStart) or any(k in low for k in ["playerstart","vehicle","auto","car","offroad","patrol","sport","sachsen","ring","start","pawn"]):
        loc = a.get_actor_location(); rot = a.get_actor_rotation()
        tags = [str(t) for t in a.tags]
        print("A|%s|%s|%.1f|%.1f|%.1f|yaw=%.1f|pitch=%.1f|roll=%.1f|tags=%s" % (label, cn, loc.x, loc.y, loc.z, rot.yaw, rot.pitch, rot.roll, tags))
# wheeled pawns specifically
print("--- wheeled pawns ---")
for a in acts:
    if a is None: continue
    if isinstance(a, unreal.WheeledVehiclePawn):
        loc = a.get_actor_location()
        print("WVP|%s|%s|%.1f|%.1f|%.1f|yaw=%.1f" % (a.get_actor_label(), a.get_class().get_name(), loc.x, loc.y, loc.z, a.get_actor_rotation().yaw))
ws = w.get_world_settings()
print("GAMEMODE_OVERRIDE", ws.get_editor_property("default_game_mode"))
