import unreal
L = unreal.BlueprintEditorLibrary
a = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
slot = unreal.find_object(None, "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed:AnimGraph.AnimGraphNode_Slot_0")
print("slot", slot)
print("tag", repr(slot.get_editor_property("tag")))
slot.set_editor_property("tag", "GE128_Tmp")
slot.set_editor_property("tag", "None")
print("tag after", repr(slot.get_editor_property("tag")))
L.compile_blueprint(a)
print("status", a.status)
print("dirty_content", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
