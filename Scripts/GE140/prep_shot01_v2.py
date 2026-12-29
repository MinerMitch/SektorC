
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
rot = pawn.get_actor_rotation()
# Front 3/4 view with sun illuminating the face
pc.set_control_rotation(unreal.Rotator(pitch=-8.0, yaw=rot.yaw + 155.0, roll=0.0))
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
if sa:
    sa.set_editor_property("target_arm_length", 195.0)
