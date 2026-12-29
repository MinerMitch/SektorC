
import unreal

eas = unreal.EditorAssetLibrary

for abp_path in [
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed",
    "/Game/SektorC/PlayerCharacter_GE140/AnimsBody/M002Body_ABP_Unarmed",
]:
    abp = eas.load_asset(abp_path)
    node = unreal.find_object(None, f"{abp_path}.{abp.get_name()}:AnimGraph.AnimGraphNode_ControlRig_0")
    assert node is not None, f"No ControlRig node in {abp_path}"

    src_in = node.find_input_pin("Source")
    alpha_in = node.find_input_pin("Alpha")
    ik_in = node.find_input_pin("ShouldDoIKTrace")
    pose_out = node.find_output_pin("Pose")

    src_links = src_in.list_connected_pins()
    dst_links = pose_out.list_connected_pins()
    print(f"=== {abp.get_name()} ===")
    print(f"  src_links={len(src_links)} dst_links={len(dst_links)}")
    assert len(src_links) == 1 and len(dst_links) == 1, "Unexpected link counts"

    upstream = src_links[0]
    downstream = dst_links[0]

    # Break all links on ControlRig node and connect upstream directly to downstream!
    src_in.break_pin_links()
    pose_out.break_pin_links()
    if alpha_in.is_valid():
        alpha_in.break_pin_links()
        alpha_in.set_pin_value("0.0")
    if ik_in.is_valid():
        ik_in.break_pin_links()
        ik_in.set_pin_value("false")

    ok = upstream.try_create_connection(downstream)
    print(f"  direct bypass connected: {ok}")
    assert ok, "Failed to connect upstream -> downstream!"

    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eas.save_loaded_asset(abp, only_if_is_dirty=False)
    print(f"  compiled & saved {abp.get_name()}")

bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eas.save_loaded_asset(bp, only_if_is_dirty=False)
print("BYPASS_ALL_DONE")
