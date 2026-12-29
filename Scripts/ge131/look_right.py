import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=unreal.GameplayStatics.get_player_pawn(w,0)
car=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn) if a.get_actor_label()=='BP_SektorC_Offroad_Salzstrasse37'][0]
p=pawn.get_actor_location(); c=car.get_actor_location()
yaw=math.degrees(math.atan2(c.y-p.y, c.x-p.x))
pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-10.0, yaw=yaw))
print('look yaw', yaw, 'car', c, car.get_actor_rotation())
