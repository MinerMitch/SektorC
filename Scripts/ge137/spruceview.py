import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=pc.get_controlled_pawn()
tx, ty = 44695.0, 474.0
sx, sy = 45250.0, 900.0
h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(sx,sy,900.0), unreal.Vector(sx,sy,-800.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pawn], unreal.DrawDebugTrace.NONE, True)
t=h.to_tuple()
gz=t[4].z
print('ground', gz, t[9].get_actor_label() if t[9] else None)
pawn.set_actor_location(unreal.Vector(sx, sy, gz+100.0), False, True)
yaw = math.degrees(math.atan2(ty-sy, tx-sx)) + 14.0
pc.set_control_rotation(unreal.Rotator(0.0, 18.0, yaw))
print('yaw', yaw)
