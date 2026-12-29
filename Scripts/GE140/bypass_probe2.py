
import unreal

eas = unreal.EditorAssetLibrary

# Check BlueprintGraphPin methods & BlueprintEditorLibrary / K2Node helpers
abp = eas.load_asset("/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed")
node = unreal.find_object(None, "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed.M002_ABP_Unarmed:AnimGraph.AnimGraphNode_ControlRig_0")
pins = node.list_all_pins()
print("PIN methods:", [a for a in dir(pins[0]) if not a.startswith("_")])
for p in pins:
    print("  PIN:", p.get_name() if hasattr(p, "get_name") else p.export_text())

# Check unreal classes with Graph / Pin / Connect / Bypass / Remove
graph_libs = [c for c in dir(unreal) if any(k in c for k in ["GraphLibrary", "BlueprintEditorLibrary", "Pin", "AnimGraph"]) and "Library" in c]
print("LIBS:", graph_libs)
for lib_name in ["BlueprintEditorLibrary", "AnimationBlueprintLibrary"]:
    if hasattr(unreal, lib_name):
        lib = getattr(unreal, lib_name)
        print(lib_name, [a for a in dir(lib) if not a.startswith("_") and any(k in a.lower() for k in ["node", "pin", "link", "remove", "graph", "connect"])])
