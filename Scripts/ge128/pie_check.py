import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
print("in_pie", les.is_in_play_in_editor())
gw = ues.get_game_world()
print("game_world", gw)
if gw:
    pc = unreal.GameplayStatics.get_player_controller(gw, 0)
    pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
    print("PC", pc, "pawn", pawn)
    if pawn:
        print("pawn loc", pawn.get_actor_location())
        m = pawn.get_component_by_class(unreal.SkeletalMeshComponent)
        if m:
            ai = m.get_anim_instance()
            print("mesh", m.get_skeletal_mesh_asset() if hasattr(m,'get_skeletal_mesh_asset') else m, "anim", ai)
    ws = gw.get_world_settings() if hasattr(gw, "get_world_settings") else None
