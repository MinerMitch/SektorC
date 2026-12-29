
import unreal, os

eas = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()

# 1. Check what AnimBPs exist in /Game/Characters/Mannequins/Anims/
print("=== Mannequin AnimBPs ===")
for a in ar.get_assets_by_path("/Game/Characters/Mannequins/Anims", recursive=True):
    if "AnimBlueprint" in str(a.asset_class_path.asset_name):
        print(" ", a.package_name)

# 2. Check our M002_ABP_Unarmed and M002Body_ABP_Unarmed
for p in [
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed",
    "/Game/SektorC/PlayerCharacter_GE140/AnimsBody/M002Body_ABP_Unarmed",
    "/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed",
]:
    o = eas.load_asset(p)
    if o:
        pc = o.get_editor_property("parent_class")
        sk = o.get_editor_property("target_skeleton")
        gc = o.generated_class()
        print(f"ABP {p}: parent={pc.get_name() if pc else None} skel={sk.get_name() if sk else None} gen={gc.get_name() if gc else None}")

# 3. Check raw strings in backup BP_ThirdPersonCharacter.uasset (GE140 original & GE140_fix) for ABP_
for bpath in [
    r"D:\SektorC\Backups\GE140\BP_ThirdPersonCharacter.uasset",
    r"D:\SektorC\Backups\GE140_fix\BP_ThirdPersonCharacter.uasset",
]:
    if os.path.exists(bpath):
        raw = open(bpath, "rb").read()
        import re
        hits = sorted(set(m.decode("ascii", "ignore") for m in re.findall(rb"[A-Za-z0-9_/]*ABP_[A-Za-z0-9_]*", raw)))
        print(f"BACKUP {os.path.basename(os.path.dirname(bpath))} ABP refs:", hits)

# 4. Check current BP_ThirdPersonCharacter Mesh / M002_Body / M002_Bottom anim_class & skeletal_mesh
bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for h in sub.k2_gather_subobject_data_for_blueprint(bp):
    d = sub.k2_find_subobject_data_from_handle(h)
    o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(d)
    if isinstance(o, unreal.SkeletalMeshComponent):
        skm = o.get_editor_property("skeletal_mesh_asset")
        ac = o.get_editor_property("anim_class")
        am = o.get_editor_property("animation_mode")
        vis = o.get_editor_property("visible")
        print(f"COMP {o.get_name()}: mesh={skm.get_name() if skm else None} mode={am} anim_class={ac.get_name() if ac else None} vis={vis}")
