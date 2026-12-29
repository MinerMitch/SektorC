import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if "DayNight" in a.get_class().get_name():
        a.set_time_of_day(13.5)
        print("TIME", a.get_formatted_time_string())
print("controlled", pawn.get_actor_label(), pawn.get_actor_location(), pawn.get_actor_rotation())
print("ctrl", pc.get_control_rotation())
pcm = pc.player_camera_manager
print("cam", pcm.get_camera_location(), pcm.get_camera_rotation())
gx, gy = -942108.2, 167468.2
yaw = math.radians(-34.7)
fx, fy = math.cos(yaw), math.sin(yaw)
rx, ry = -math.sin(yaw), math.cos(yaw)
def st(loc):
    dx, dy = loc.x-gx, loc.y-gy
    return (round((dx*fx+dy*fy)/100.0,1), round((dx*rx+dy*ry)/100.0,1))
print("pawn st", st(pawn.get_actor_location()))
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    loc = a.get_actor_location(); rot = a.get_actor_rotation()
    vel = a.get_component_by_class(unreal.SkeletalMeshComponent).get_physics_linear_velocity()
    print(a.get_actor_label(), "st", st(loc), "z", round(loc.z,1), "p%.1f y%.1f r%.1f" % (rot.pitch, rot.yaw, rot.roll), "vz", round(vel.z,1))
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE139/shots/01_spieler_sachsenring_start.png")
print("shot")
