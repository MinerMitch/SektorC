
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
rot = pawn.get_actor_rotation()
pc.set_control_rotation(unreal.Rotator(pitch=-6.0, yaw=rot.yaw + 155.0, roll=0.0))
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
if sa:
    sa.set_editor_property("target_arm_length", 185.0)
