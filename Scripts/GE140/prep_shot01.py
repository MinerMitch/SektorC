
import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
# Rotate control rotation to face front 3/4 of m_002, and bring spring arm closer for clear face/outfit view
rot = pawn.get_actor_rotation()
# In ThirdPerson, SpringArm looks along ControlRotation; facing pawn front means ControlRotation = pawn.yaw + 160 deg
front_rot = unreal.Rotator(pitch=-10.0, yaw=rot.yaw + 160.0, roll=0.0)
pc.set_control_rotation(front_rot)
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
if sa:
    sa.set_editor_property("target_arm_length", 210.0)
print("Set front 3/4 camera rot:", front_rot)
