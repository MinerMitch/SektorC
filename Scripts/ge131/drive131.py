import unreal, time
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
car=pc.get_controlled_pawn()
m=car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
p0=car.get_actor_location()
print("start", p0)
for k in range(30):
    m.set_throttle_input(1.0)
    time.sleep(0.1)
p1=car.get_actor_location()
print("end", p1, "dist", ((p1.x-p0.x)**2+(p1.y-p0.y)**2)**0.5, "speed", car.get_velocity().length())
m.set_throttle_input(0.0); m.set_brake_input(1.0)

