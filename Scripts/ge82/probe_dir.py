
import unreal, os, math

act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

# Tower center is (11450, -23180, Z=1722..4934). Nave extends East to X=17416, Y=-24768..-21893.
# In the GE-81 screenshots, looking from the gravel path toward the church:
# - Trees are on the LEFT
# - The church nave is in front-right, the tower rises on its LEFT
# - The cream Gründerzeit building is attached to the RIGHT side of the church nave!
# Since the tower is at X=11450 (WEST end of nave X=11464..17416):
# If tower is on the LEFT and nave extends to the RIGHT, we are looking NORTH (-Y in UE, since +X is East, -Y is North)!
# Wait: in UE (+X = East, +Y = South, -Y = North):
# If camera is SOUTH of the church (+Y > -21893, e.g. Y = -19500? Wait: earlier we were at Y=-20300 and saw a building!
# Let's raycast 8 directions at Z=2800 from (13500, -23200) to see which side is OPEN PARK vs BUILDINGS!)

origin = unreal.Vector(13500.0, -23200.0, 2800.0)
for deg in range(0, 360, 45):
    rad = math.radians(deg)
    end = unreal.Vector(origin.x + math.cos(rad)*6000.0, origin.y + math.sin(rad)*6000.0, 2800.0)
    hit = unreal.SystemLibrary.line_trace_single(
        world, origin, end, unreal.TraceTypeQuery.ECC_VISIBILITY,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    if hit:
        loc = hit.to_tuple()[4]
        actor = hit.to_tuple()[9]
        dist = math.hypot(loc.x - origin.x, loc.y - origin.y)
        print(f"DIR {deg:3d} deg: HIT {actor.get_actor_label() if actor else None} at dist={dist:.0f} cm ({loc.x:.0f}, {loc.y:.0f})")
    else:
        print(f"DIR {deg:3d} deg: OPEN (>6000 cm)")

# Also raycast from tower center (11450, -23180, 3500) outward
origin2 = unreal.Vector(11450.0, -23180.0, 3500.0)
for deg in range(0, 360, 45):
    rad = math.radians(deg)
    start = unreal.Vector(origin2.x + math.cos(rad)*600.0, origin2.y + math.sin(rad)*600.0, 3500.0)
    end = unreal.Vector(origin2.x + math.cos(rad)*6000.0, origin2.y + math.sin(rad)*6000.0, 3500.0)
    hit = unreal.SystemLibrary.line_trace_single(
        world, start, end, unreal.TraceTypeQuery.ECC_VISIBILITY,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    if hit:
        loc = hit.to_tuple()[4]
        actor = hit.to_tuple()[9]
        dist = math.hypot(loc.x - origin2.x, loc.y - origin2.y)
        print(f"TOWER {deg:3d} deg: HIT {actor.get_actor_label() if actor else None} at dist={dist:.0f} cm")
    else:
        print(f"TOWER {deg:3d} deg: OPEN (>6000 cm)")
