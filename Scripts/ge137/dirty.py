import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
dc = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
dm = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
open(r"D:\SektorC\Scripts\ge137\dirty.txt","w",encoding="utf-8").write("IN_PIE %s\nDIRTY_CONTENT %s %s\nDIRTY_MAPS %s %s" % (les.is_in_play_in_editor(), len(dc), dc[:20], len(dm), dm[:20]))
