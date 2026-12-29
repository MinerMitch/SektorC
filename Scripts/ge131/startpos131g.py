import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=pc.get_controlled_pawn()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label() in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37"):
        o,e=a.get_actor_bounds(False); print(a.get_actor_label(), o, e, a.get_actor_rotation())
px,py=-18445.0,-1717.0
pawn.set_actor_location(unreal.Vector(px,py,2320.0), False, True)
yaw=math.degrees(math.atan2(-3137-py, -19525-px))
pc.set_control_rotation(unreal.Rotator(roll=0.0,pitch=-8.0,yaw=yaw))
print("pawn", pawn.get_actor_location(), yaw)
