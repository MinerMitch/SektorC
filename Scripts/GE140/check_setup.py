
import unreal

eas = unreal.EditorAssetLibrary

# 1. Compile and check M002_ABP_Unarmed
abp = eas.load_asset("/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed")
print("M002_ABP_Unarmed:", abp)
if abp:
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    gen = abp.generated_class()
    print("  generated_class:", gen)
    print("  target_skeleton:", abp.get_editor_property("target_skeleton").get_path_name())
    eas.save_loaded_asset(abp)

# 2. Check m_tal_nrw_base materials & LODs
m_base = eas.load_asset("/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_base")
if m_base:
    mats = [str(m.material_interface.get_path_name()) if m.material_interface else None for m in m_base.get_editor_property("materials")]
    print("m_tal_nrw_base mats:", mats)

# 3. Check if Blueprint has BeginPlay / ConstructionScript or how SektorCPedestrian works
# Also check if we can set leader_pose_component or if GroomComponent works in SubobjectDataSubsystem
print("GroomComponent class:", getattr(unreal, "GroomComponent", None))
if hasattr(unreal, "GroomComponent"):
    gc_cdo = unreal.get_default_object(unreal.GroomComponent)
    for p in ["groom_asset", "binding_asset", "attachment_name"]:
        try:
            print(f"  GroomComponent.{p} =", gc_cdo.get_editor_property(p))
        except Exception as e:
            print(f"  GroomComponent.{p} err:", e)

# 4. Check Groom assets for m_002 (hair colors / materials)
for gpath in [
    "/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Hair_S_Messy",
    "/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Hair_S_CurlyFade",
    "/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Beard_S_Full",
    "/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Mustache_L_Messy",
]:
    g = eas.load_asset(gpath)
    print(f"Groom {gpath}: {g}")
