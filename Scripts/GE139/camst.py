import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
pcm = pc.player_camera_manager
gx, gy = -942108.2, 167468.2
yaw = math.radians(-34.7)
fx, fy = math.cos(yaw), math.sin(yaw)
rx, ry = -math.sin(yaw), math.cos(yaw)
def st(loc):
    dx, dy = loc.x-gx, loc.y-gy
    return ((dx*fx+dy*fy)/100.0, (dx*rx+dy*ry)/100.0)
print("pawn st", st(pawn.get_actor_location()), "actor yaw", pawn.get_actor_rotation().yaw)
print("cam st", st(pcm.get_camera_location()), "cam rot", pcm.get_camera_rotation())
print("ctrl", pc.get_control_rotation())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    print(a.get_actor_label(), "st", st(a.get_actor_location()))
