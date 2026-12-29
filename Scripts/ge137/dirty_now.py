import unreal
OUT=[]
OUT.append('DIRTY_MAPS ' + str([p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]))
OUT.append('DIRTY_CONTENT ' + str([p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]))
open(r'D:\SektorC\Scripts\ge137\dirty_now.txt','w',encoding='utf-8').write('\n'.join(OUT))
