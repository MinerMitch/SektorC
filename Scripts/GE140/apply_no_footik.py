
import unreal

eas = unreal.EditorAssetLibrary

for abp_path in [
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed",
    "/Game/SektorC/PlayerCharacter_GE140/AnimsBody/M002Body_ABP_Unarmed",
]:
    abp = eas.load_asset(abp_path)
    obj_path = f"{abp_path}.{abp.get_name()}:AnimGraph.AnimGraphNode_ControlRig_0"
    node = unreal.find_object(None, obj_path)
    assert node is not None, f"Missing node in {abp_path}"

    # List pins first
    pins = node.list_all_pins()
    print(f"=== {abp.get_name()} pins ===")
    for p in pins:
        print(f"  pin: {p}")

    # Disable ControlRig cleanly by clearing control_rig_class (pure pass-through, 0 FootIK)
    node.modify()
    inner = node.get_editor_property("node")
    print("  before control_rig_class:", inner.get_editor_property("control_rig_class"))
    inner.set_editor_property("control_rig_class", None)
    try:
        inner.set_editor_property("default_control_rig_class", None)
    except Exception:
        pass
    node.set_editor_property("node", inner)

    # Also check after
    inner2 = node.get_editor_property("node")
    print("  after control_rig_class:", inner2.get_editor_property("control_rig_class"))

    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eas.save_loaded_asset(abp, only_if_is_dirty=False)
    print(f"  compiled & saved {abp.get_name()}")

# Also re-compile & save BP_ThirdPersonCharacter to be 100% clean
bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eas.save_loaded_asset(bp, only_if_is_dirty=False)
print("BP_ThirdPersonCharacter compiled & saved")
