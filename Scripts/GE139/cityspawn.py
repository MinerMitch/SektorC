import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
cur = pc.get_controlled_pawn()
mv = cur.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
if mv:
    mv.set_throttle_input(0.0)
    mv.set_brake_input(1.0)
cls = unreal.load_class(None, "/Game/CitySampleVehicles/vehicle02_Car/BP_vehicle02_Car.BP_vehicle02_Car_C")
print("cls", cls)
gx, gy = -942108.2, 167468.2
yaw = math.radians(-34.7)
fx, fy = math.cos(yaw), math.sin(yaw)
s = -20.0
x = gx + fx*s*100
y = gy + fy*s*100
actor = None
try:
    actor = unreal.GameplayStatics.begin_deferred_actor_spawn_from_class(w, cls, unreal.Transform(unreal.Vector(x, y, 4000.0), unreal.Rotator(0,0,-34.7)))
    actor = unreal.GameplayStatics.finish_spawning_actor(actor, unreal.Transform(unreal.Vector(x, y, 4000.0), unreal.Rotator(0,0,-34.7)))
except Exception as e:
    print("spawn err", e)
print("spawned", actor, actor.get_actor_location() if actor else None)
if actor:
    actor.set_actor_label("GE139_CitySample_Test")
