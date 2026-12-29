
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
inpie = les.is_in_play_in_editor()
gw = ues.get_game_world()
pawn = None
cls = None
alive = False
if gw:
    pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
    if pawn:
        cls = pawn.get_class().get_name()
        try:
            alive = not pawn.is_actor_being_destroyed()
        except Exception:
            alive = True
print("IN_PIE=%s WORLD=%s PAWN=%s ALIVE=%s" % (inpie, gw.get_name() if gw else None, cls, alive))
