import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
car=pc.get_controlled_pawn()
x, y = -18500.0, -5500.0
h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,8000.0), unreal.Vector(x,y,-2000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [car], unreal.DrawDebugTrace.NONE, True)
t=h.to_tuple()
print('ground', t[4].z, t[9].get_actor_label() if t[9] else None)
yaw = math.degrees(math.atan2(-3500.0, 4500.0))
car.set_actor_location_and_rotation(unreal.Vector(x, y, t[4].z + 80.0), unreal.Rotator(0.0, 0.0, yaw), False, True)
m=car.get_component_by_class(unreal.SkeletalMeshComponent)
if m:
    m.set_physics_linear_velocity(unreal.Vector(0,0,0), False)
    m.set_physics_angular_velocity_in_degrees(unreal.Vector(0,0,0), False)
mv = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
mv.set_throttle_input(0.0)
mv.set_brake_input(0.0)
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label()=='SektorC_DayNightManager':
        a.set_time_of_day(13.0)
        print('TIME', a.get_formatted_time_string())
print('car', car.get_actor_label(), car.get_actor_location(), car.get_actor_rotation())
