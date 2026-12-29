import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if w:
    pc=unreal.GameplayStatics.get_player_controller(w,0)
    car=pc.get_controlled_pawn()
    mv = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
    if mv:
        mv.set_throttle_input(0.0)
        mv.set_brake_input(1.0)
if les.is_in_play_in_editor():
    les.editor_request_end_play()
print('END_REQUESTED', les.is_in_play_in_editor())
