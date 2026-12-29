
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
pc.set_control_rotation(unreal.Rotator(pitch=-12.0, yaw=pawn.get_actor_rotation().yaw, roll=0.0))
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
if sa:
    sa.set_editor_property("target_arm_length", 400.0)
print("Restored camera")
