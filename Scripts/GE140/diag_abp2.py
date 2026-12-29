
import unreal, os, re

eas = unreal.EditorAssetLibrary

for bpath in [
    r"D:\SektorC\Backups\GE140\BP_ThirdPersonCharacter.uasset",
    r"D:\SektorC\Backups\GE140_fix\BP_ThirdPersonCharacter.uasset",
]:
    if os.path.exists(bpath):
        raw = open(bpath, "rb").read()
        hits = sorted(set(m.decode("ascii", "ignore") for m in re.findall(rb"[A-Za-z0-9_/]*ABP_[A-Za-z0-9_]*", raw)))
        print(f"BACKUP {os.path.basename(os.path.dirname(bpath))} ABP refs:", hits)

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

# Also inspect M002_ABP_Unarmed generated_class & M002_BS_Idle_Walk_Run samples
for p in [
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed",
    "/Game/SektorC/PlayerCharacter_GE140/AnimsBody/M002Body_ABP_Unarmed",
]:
    o = eas.load_asset(p)
    if o:
        gc = o.generated_class()
        sk = o.get_editor_property("target_skeleton")
        print(f"ABP {p}: skel={sk.get_name() if sk else None} gen={gc.get_name() if gc else None}")

for bsp in [
    "/Game/SektorC/PlayerCharacter_GE140/Anims/M002_BS_Idle_Walk_Run",
    "/Game/SektorC/PlayerCharacter_GE140/AnimsBody/M002Body_BS_Idle_Walk_Run",
]:
    bs = eas.load_asset(bsp)
    if bs:
        samples = bs.get_editor_property("sample_data")
        print(f"BS {bsp}: {len(samples)} samples")
        for s in samples:
            anim = s.get_editor_property("animation")
            sv = s.get_editor_property("sample_value")
            print(f"   val=({sv.x:.1f},{sv.y:.1f}) anim={anim.get_name() if anim else None}")
