import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if not les.is_in_play_in_editor():
    les.editor_request_begin_play()
    print("BEGIN_REQUESTED")
else:
    print("ALREADY_IN_PIE")

gw = ues.get_game_world()
print("GAME_WORLD", gw.get_name() if gw else None)
if not gw:
    raise SystemExit(0)

pc = unreal.GameplayStatics.get_player_controller(gw, 0)
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
print("PC", pc.get_class().get_name() if pc else None)
print("PAWN", pawn.get_class().get_name() if pawn else None, pawn.get_actor_location() if pawn else None)

# list input_key availability
print("HAS_INPUT_KEY", hasattr(pc, "input_key") if pc else False)
print("PC_FUNCS", [n for n in dir(pc) if "input" in n.lower() or "teleport" in n.lower() or "vehicle" in n.lower()][:40] if pc else None)
