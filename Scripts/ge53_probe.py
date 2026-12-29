
import unreal

for cname in [
    '/Script/SektorC.SektorCSurveillanceSubsystem',
    '/Script/SektorC.SektorCSurveillanceCamera',
    '/Script/SektorC.SektorCInformantNPC',
    '/Script/SektorC.SektorCFalseTrail',
]:
    c = unreal.load_class(None, cname)
    print('CLASS:', cname, '->', bool(c), c)

sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ew = sub.get_editor_world()
pw = sub.get_game_world()
print('EDITOR_WORLD:', ew, 'PIE_WORLD:', pw)
all_ed_actors = eas.get_all_level_actors()
print('EDITOR_ACTOR_COUNT:', len(all_ed_actors))

# Find PlayerStart and existing landmarks/props near Salzstrasse 37
ps_loc = unreal.Vector(-16930.0, -8118.0, 2116.8)
for a in all_ed_actors:
    lbl = a.get_actor_label()
    if any(k in lbl for k in ['PlayerStart', 'Schlossschule', 'Salz', 'Vehicle', 'Car', 'Auto', 'Tesla']):
        loc = a.get_actor_location()
        print(f'REF: {lbl} @ ({loc.x:.0f}, {loc.y:.0f}, {loc.z:.0f})')

# Sample ground heights around Salzstrasse 37 in a grid to pick clean sidewalk/street spots
w = pw if pw else ew
print('--- GROUND PROBE AROUND SALZSTRASSE 37 ---')
candidates = [
    ('Salz37_NordOst',  -16400, -7600),
    ('Salz37_SuedWest', -17500, -8600),
    ('Salz37_Kreuzung', -15600, -6800),
    ('Salz_Strasse_W',  -18500, -9400),
    ('Bergstrasse_N',   -14800, -6000),
    ('Bergstrasse_O',   -13800, -5200),
    ('Salz_Hof_N',      -16200, -8700),
    ('Salz_Ecke_S',     -17700, -7300),
    ('Kuechwald_N',     -15200, -8200),
    ('Schlossschule_W', -13200, -7200),
    ('Promenade_1',     -12000, -6500),
    ('Salz37_Vorplatz', -16700, -7900),
    ('Salz37_Gegenueber', -17150, -8350),
    ('Salz_Ost_Gehweg', -15950, -7200),
    ('Salz_West_Gehweg', -18050, -9000),
]
for name, x, y in candidates:
    start = unreal.Vector(x, y, 5000.0)
    end = unreal.Vector(x, y, -500.0)
    hit = unreal.SystemLibrary.line_trace_single(
        w, start, end,
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        False, [], unreal.DrawDebugTrace.NONE, True
    )
    if hit:
        res = hit.to_tuple()
        # res: (blocking_hit, initial_overlap, time, distance, location, impact_point, normal, impact_normal, phys_mat, hit_actor, hit_comp, ...)
        imp = res[5]
        act = res[9]
        aname = act.get_actor_label() if act else 'None'
        print(f'  {name:18s}: ({x:7d},{y:7d}) -> Z={imp.z:7.1f} hit={aname}')
    else:
        print(f'  {name:18s}: NO HIT')
