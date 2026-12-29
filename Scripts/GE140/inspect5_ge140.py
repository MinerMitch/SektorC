
import unreal

eas = unreal.EditorAssetLibrary
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

print("=== Check existing SektorCPedestrian in world ===")
world = ues.get_editor_world()
peds = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.load_class(None, "/Script/SektorC.SektorCPedestrian"))
print("Pedestrian count:", len(peds))
for p in peds[:3]:
    bm = p.get_editor_property("base_mesh")
    body = p.get_editor_property("body_mesh")
    top = p.get_editor_property("top_mesh")
    bot = p.get_editor_property("bottom_mesh")
    shoes = p.get_editor_property("shoes_mesh")
    face = p.get_editor_property("face_mesh")
    wa = p.get_editor_property("walk_anim")
    ia = p.get_editor_property("idle_anim")
    print(f"  Ped {p.get_name()}:")
    print("    base:", bm.get_editor_property("skeletal_mesh_asset").get_path_name() if bm and bm.get_editor_property("skeletal_mesh_asset") else None)
    print("    body:", body.get_editor_property("skeletal_mesh_asset").get_path_name() if body and body.get_editor_property("skeletal_mesh_asset") else None)
    print("    top:", top.get_editor_property("skeletal_mesh_asset").get_path_name() if top and top.get_editor_property("skeletal_mesh_asset") else None)
    print("    bot:", bot.get_editor_property("skeletal_mesh_asset").get_path_name() if bot and bot.get_editor_property("skeletal_mesh_asset") else None)
    print("    shoes:", shoes.get_editor_property("skeletal_mesh_asset").get_path_name() if shoes and shoes.get_editor_property("skeletal_mesh_asset") else None)
    print("    face:", face.get_editor_property("skeletal_mesh_asset").get_path_name() if face and face.get_editor_property("skeletal_mesh_asset") else None)
    print("    face anim:", face.get_editor_property("anim_class").get_path_name() if face and face.get_editor_property("anim_class") else None)
    print("    walk_anim:", wa.get_path_name() if wa else None)
    print("    idle_anim:", ia.get_path_name() if ia else None)

print("\n=== Check BP_CrowdCharacter CDO defaults ===")
bp_cc = eas.load_asset("/Game/CitySampleCrowd/Blueprints/BP_CrowdCharacter")
if bp_cc:
    cdo = unreal.get_default_object(bp_cc.generated_class())
    for prop in ["face", "body", "top", "bottom", "shoes", "hair", "beard", "mustache"]:
        try:
            comp = cdo.get_editor_property(prop)
            if isinstance(comp, unreal.SkeletalMeshComponent):
                ac = comp.get_editor_property("anim_class")
                sm = comp.get_editor_property("skeletal_mesh_asset")
                print(f"  {prop}: mesh={sm.get_path_name() if sm else None}, anim={ac.get_path_name() if ac else None}")
            elif comp:
                print(f"  {prop}: {type(comp).__name__}")
        except Exception as e:
            print(f"  {prop}: err {e}")

print("\n=== Check Skeleton bone counts & sample bones ===")
for label, mesh_path in [
    ("Quinn", "/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple"),
    ("CrowdBase", "/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_base"),
    ("CrowdBody", "/Game/CitySampleCrowd/Character/Male/NormalWeight/Meshes/m_tal_nrw_body"),
    ("CrowdFace", "/Game/CitySampleCrowd/Character/Male/m_002/Face/m_002_nrw_FaceMesh"),
]:
    m = eas.load_asset(mesh_path)
    if m:
        sk = m.get_editor_property("skeleton")
        # Use IKRigController or ref skeleton via SkeletalMesh
        # Let's check what methods exist on SkeletalMesh / Skeleton
        try:
            # Create temp IKRig? No, just check bone names via ControlRig or AnimationLibrary or SkinWeight
            pass
        except Exception:
            pass
        print(f"  {label}: skel={sk.get_path_name() if sk else None}, bounds={m.get_bounds()}")

print("\n=== Check IKRig / IKRetargeter Python APIs ===")
for cls_name in ["IKRigDefinition", "IKRigController", "IKRetargeter", "IKRetargeterController", "IKRetargetBatchOperation", "AnimBlueprintFactory", "RetargetOpBase"]:
    cls = getattr(unreal, cls_name, None)
    print(f"  unreal.{cls_name}: {cls is not None}")
    if cls_name == "IKRetargeterController" and cls:
        methods = [m for m in dir(cls) if not m.startswith("_") and any(k in m.lower() for k in ["rig", "chain", "op", "auto", "pose", "get_controller"])]
        print("    methods:", methods[:30])
    if cls_name == "IKRigController" and cls:
        methods = [m for m in dir(cls) if not m.startswith("_") and any(k in m.lower() for k in ["mesh", "chain", "auto", "bone", "root", "get_controller"])]
        print("    methods:", methods[:30])

print("\n=== Check RTG_metahuman_base_skel_AnimBP CDO ===")
rtg_abp = eas.load_asset("/Game/MetaHumans/Common/Common/RTG_metahuman_base_skel_AnimBP")
if rtg_abp:
    cdo = unreal.get_default_object(rtg_abp.generated_class())
    print("  CDO:", cdo)
    for attr in dir(cdo):
        if "retarget" in attr.lower() or "ik" in attr.lower() or "mesh" in attr.lower() or "source" in attr.lower():
            print("   ", attr)
