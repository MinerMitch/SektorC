
import unreal, warnings
warnings.filterwarnings("ignore")

eas = unreal.EditorAssetLibrary

for abp_path in [
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed",
    "/Game/SektorC/PlayerCharacter_GE140/AnimsBody/M002Body_ABP_Unarmed",
]:
    abp = eas.load_asset(abp_path)
    obj_path = f"{abp_path}.{abp.get_name()}:AnimGraph.AnimGraphNode_ControlRig_0"
    node = unreal.find_object(None, obj_path)
    inner = node.get_editor_property("node")
    print(f"=== {abp.get_name()} inner dir ===")
    print([a for a in dir(inner) if not a.startswith("_")])
    node.modify()
    # Try setting alpha=0.0 AND clearing control_rig_class / control_rig_asset if present
    for prop, val in [
        ("alpha", 0.0),
        ("control_rig_class", None),
        ("default_control_rig_class", None),
    ]:
        try:
            inner.set_editor_property(prop, val)
            print(f"  set inner.{prop} = {val}")
        except Exception as e:
            print(f"  skip inner.{prop}: {e}")
    node.set_editor_property("node", inner)

    # Also check pins & bypass if possible (set ShouldDoIKTrace default to false)
    for p in node.list_all_pins():
        try:
            pname = p.get_name() if hasattr(p, "get_name") else str(p)
            pdir = [a for a in dir(p) if not a.startswith("_")]
            if "ShouldDoIKTrace" in pname or "Alpha" in pname:
                print("  pin match:", pname, pdir)
        except Exception:
            pass

    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eas.save_loaded_asset(abp, only_if_is_dirty=False)
    print(f"  compiled & saved {abp.get_name()}")

bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eas.save_loaded_asset(bp, only_if_is_dirty=False)
print("ALL_SAVED")
