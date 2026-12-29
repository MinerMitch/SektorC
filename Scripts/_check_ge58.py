import unreal
a=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_class().get_name().startswith('SektorCDayNightManager')][0]
a.call_method('AdvanceCalendarDays',(11,)); print('+11', a.call_method('GetFormattedDateString'))
a.call_method('AdvanceCalendarDays',(-11,)); print('back', a.call_method('GetFormattedDateString'), a.get_editor_property('DayOfYear'))
print('saved', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())

