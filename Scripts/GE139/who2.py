import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("controlled", pawn.get_actor_label(), pawn.get_class().get_name(), pawn.get_actor_location())
gx, gy = -942108.2, 167468.2
yaw = math.radians(-34.7)
fx, fy = math.cos(yaw), math.sin(yaw)
rx, ry = -math.sin(yaw), math.cos(yaw)
def st(loc):
    dx, dy = loc.x-gx, loc.y-gy
    return (round((dx*fx+dy*fy)/100.0,1), round((dx*rx+dy*ry)/100.0,1))
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn):
    loc = a.get_actor_location()
    vel = a.get_velocity()
    spd = (vel.x**2+vel.y**2+vel.z**2)**0.5*0.036
    print("P", a.get_actor_label(), "st", st(loc), "z", round(loc.z,1), "kmh", round(spd,1), "yaw", round(a.get_actor_rotation().yaw,1))
