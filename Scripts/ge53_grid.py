
import unreal

ed_w = unreal.find_object(None, '/Game/SektorC/Maps/L_Schlossberg.L_Schlossberg')
sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
pw = sub.get_game_world()
print('FOUND_ED_WORLD:', ed_w, 'PIE_WORLD:', pw)

# Scan around Salzstrasse 37 (-16930, -8118) along street corridors for clean sidewalk & road hits
w = pw if pw else ed_w
sidewalks = []
facades = []

# Sample in a 100m x 100m area around PlayerStart (-16930, -8118) at 400cm steps, plus toward Schlossschule (-13200, -7200)
pts = []
for dx in range(-2800, 4800, 400):
    for dy in range(-2400, 3200, 400):
        pts.append((-16930 + dx, -8118 + dy))

for x, y in pts:
    hit = unreal.SystemLibrary.line_trace_single(
        w, unreal.Vector(x, y, 4500.0), unreal.Vector(x, y, -500.0),
        unreal.TraceTypeQuery.ECC_VISIBILITY,
        False, [], unreal.DrawDebugTrace.NONE, True
    )
    if hit:
        res = hit.to_tuple()
        imp = res[5]
        act = res[9]
        aname = act.get_actor_label() if act else ''
        if 'Buergersteig' in aname:
            sidewalks.append((x, y, imp.z, aname))

print(f'Found {len(sidewalks)} Buergersteig points. Sample 25 well-spaced:')
picked = []
for pt in sidewalks:
    if all((pt[0]-p[0])**2 + (pt[1]-p[1])**2 > 650**2 for p in picked):
        picked.append(pt)
        print(f'  SW: ({pt[0]:7.0f}, {pt[1]:7.0f}, Z={pt[2]:7.1f})')
    if len(picked) >= 25:
        break
