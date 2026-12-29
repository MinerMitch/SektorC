import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("controlled", pawn.get_actor_label(), pawn.get_class().get_name())
gx, gy = -942108.2, 167468.2
yaw = math.radians(-34.7)
fx, fy = math.cos(yaw), math.sin(yaw)
rx, ry = -math.sin(yaw), math.cos(yaw)
s, t = -12.0, -8.5
x = gx + fx*s*100 + rx*t*100
y = gy + fy*s*100 + ry*t*100
# ground
res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,4600), unreal.Vector(x,y,2500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pawn], unreal.DrawDebugTrace.NONE, True)
gz = 3960
for h in res or []:
    tt = h.to_tuple()
    if tt[0] and tt[9] and "Gantry" not in tt[9].get_actor_label():
        gz = tt[4].z
        print("ground", tt[9].get_actor_label(), gz)
        break
if isinstance(pawn, unreal.Character):
    pawn.set_actor_location(unreal.Vector(x, y, gz + 96.0), False, True)
    # look toward grid center around s=-1, t=0
    tx = gx + fx*(-1.0)*100
    ty = gy + fy*(-1.0)*100
    look = math.degrees(math.atan2(ty - y, tx - x))
    pc.set_control_rotation(unreal.Rotator(0.0, -12.0, look))
    print("moved", pawn.get_actor_location(), "look", look)
else:
    print("not character")
