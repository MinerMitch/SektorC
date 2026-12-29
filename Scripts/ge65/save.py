import unreal
print('cvar', unreal.SystemLibrary.get_console_variable_int_value('sc.StoryMissions'), unreal.SystemLibrary.get_console_variable_int_value('sc.DoesNotExist_x'))
m=unreal.load_asset('/Game/SektorC/VFX/M_VFX_Schneefall_Winter_PlayerFollow')
try: print('matstats', unreal.MaterialEditingLibrary.get_statistics(m).num_pixel_shader_instructions)
except Exception as e: print('stat err',e)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True,True)
d=unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()+unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print('dirty',len(d))
