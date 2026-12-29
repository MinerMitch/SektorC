import unreal
for s in unreal.ObjectIterator(unreal.AnimGraphNode_Slot):
    print(s.get_path_name(), repr(s.get_editor_property("tag")))
