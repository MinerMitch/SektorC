import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
dn = [a for a in eas.get_all_level_actors() if a.get_actor_label()=='SektorC_DayNightManager'][0]
names = [p for p in dir(dn) if not p.startswith('_') and ('time' in p.lower() or 'hour' in p.lower() or 'clock' in p.lower())]
vals = []
for p in names:
    try:
        vals.append(p + '=' + str(dn.get_editor_property(p)))
    except Exception:
        vals.append(p)
print('\n'.join(vals))
print('FMT', dn.get_formatted_time_string())
