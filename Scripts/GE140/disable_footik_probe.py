
import unreal

eas = unreal.EditorAssetLibrary

for abp_path in [
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed",
    "/Game/SektorC/PlayerCharacter_GE140/AnimsBody/M002Body_ABP_Unarmed",
]:
    abp = eas.load_asset(abp_path)
    print(f"=== {abp_path} ===")
    # Try finding AnimGraphNode_ControlRig subobjects inside the AnimBlueprint package
    # Check what properties/methods abp has for graphs
    graph_attrs = [a for a in dir(abp) if "graph" in a.lower() or "node" in a.lower() or "rig" in a.lower()]
    print("  abp attrs:", graph_attrs[:20])
    # Try find_object for AnimGraphNode_ControlRig
    pkg = abp.get_outer()
    print("  pkg:", pkg.get_name())
    # Use AssetRegistry or EditorUtilityLibrary / Python find_object
    found_nodes = []
    for i in range(10):
        for gname in ["AnimGraph", "AnimGraph_0"]:
            obj_path = f"{abp_path}.{abp.get_name()}:{gname}.AnimGraphNode_ControlRig_{i}"
            o = unreal.find_object(None, obj_path)
            if o:
                found_nodes.append((obj_path, o))
    print("  found_nodes:", len(found_nodes))
    for path, node in found_nodes:
        print("   NODE:", path, type(node))
        nprops = [a for a in dir(node) if not a.startswith("_") and any(k in a.lower() for k in ["node", "alpha", "rig", "pin", "class", "enable"])]
        print("   props:", nprops[:25])
        try:
            inner = node.get_editor_property("node")
            print("   inner:", type(inner))
            iprops = [a for a in dir(inner) if not a.startswith("_")]
            print("   inner props:", [p for p in iprops if any(k in p.lower() for k in ["alpha", "rig", "class", "enable", "weight", "blend", "scale"])])
        except Exception as e:
            print("   inner err:", e)
