import unreal
pk = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print("saved", unreal.EditorLoadingAndSavingUtils.save_packages(pk, False))
print("dirty_content", [x.get_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
abs_ = set()
for s in unreal.ObjectIterator(unreal.AnimGraphNode_Slot):
    p = s.get_path_name().split(":")[0]
    abs_.add(p)
for m in unreal.ObjectIterator(unreal.AnimGraphNode_SequencerMixerTarget) if hasattr(unreal, "AnimGraphNode_SequencerMixerTarget") else []:
    abs_.add("MIXERNODE " + m.get_path_name())
print("loaded ABPs with slot nodes:", sorted(abs_))
