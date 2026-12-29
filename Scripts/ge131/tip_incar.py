import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
car=pc.get_controlled_pawn()
print('controlled', car.get_actor_label())
l=car.get_actor_location()
car.set_actor_location_and_rotation(unreal.Vector(l.x, l.y, l.z+60), unreal.Rotator(roll=85.0, pitch=3.0, yaw=-20.0), False, True)
print('tipped')
