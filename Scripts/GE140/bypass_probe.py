
import unreal

eas = unreal.EditorAssetLibrary

for abp_path in [
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed",
    "/Game/SektorC/PlayerCharacter_GE140/AnimsBody/M002Body_ABP_Unarmed",
]:
    abp = eas.load_asset(abp_path)
    graphs = abp.get_animation_graphs()
    print(f"=== {abp.get_name()} graphs: {len(graphs)} ===")
    for g in graphs:
        print("  graph:", g.get_name(), [a for a in dir(g) if not a.startswith("_") and any(k in a.lower() for k in ["node", "link", "pin", "remove", "connect", "get"])])
        nodes = g.get_editor_property("nodes") if hasattr(g, "get_editor_property") else []
        print("  nodes count:", len(nodes))
        for n in nodes:
            print("    node:", n.get_name(), type(n).__name__)
    # Inspect pin methods on AnimGraphNode_ControlRig_0
    node = unreal.find_object(None, f"{abp_path}.{abp.get_name()}:AnimGraph.AnimGraphNode_ControlRig_0")
    if node:
        for p in node.list_all_pins():
            print("  PIN attrs:", [a for a in dir(p) if not a.startswith("_")])
            break
    break
