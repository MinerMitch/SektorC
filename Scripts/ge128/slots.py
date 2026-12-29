import unreal
L = unreal.BlueprintEditorLibrary
found = []
for cls_name in ["AnimGraphNode_Slot", "AnimGraphNode_ControlRig", "AnimGraphNode_Root"]:
    cls = getattr(unreal, cls_name, None)
    if not cls: continue
    for o in unreal.ObjectIterator(cls):
        p = o.get_path_name()
        if "ABP_Unarmed" in p:
            found.append((cls_name, p, repr(L.get_node_comment(o))))
for f in found: print(f)
