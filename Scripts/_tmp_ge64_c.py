import unreal
EAS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
dn=[a for a in EAS.get_all_level_actors() if a.get_class().get_name()=='SektorCDayNightManager'][0]
dn.call_method('SetTimeOfDay',args=(float(open(r'D:\SektorC\Scripts\_ge64_orig.txt').read()),))
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
print("DIRTY",len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())+len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))

