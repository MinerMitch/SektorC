
import unreal

eas = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)

ANIM_DIR = "/Game/SektorC/PlayerCharacter_GE140/Anims"
BODY_ANIM_DIR = "/Game/SektorC/PlayerCharacter_GE140/AnimsBody"

bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
assert bp, "BP_ThirdPersonCharacter missing"
bp.modify()

g_hair = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Hair_S_CurlyFade")
gb_hair = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Hair_S_CurlyFade")
g_beard = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Beard_S_Full")
gb_beard = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Beard_S_Full")
g_mustache = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Mustache_L_Messy")
gb_mustache = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Mustache_L_Messy")

abp_base = eas.load_asset(f"{ANIM_DIR}/M002_ABP_Unarmed")
abp_body = eas.load_asset(f"{BODY_ANIM_DIR}/M002Body_ABP_Unarmed")

groom_targets = {
    "M002_Hair": (g_hair, gb_hair),
    "M002_Beard": (g_beard, gb_beard),
    "M002_Mustache": (g_mustache, gb_mustache),
}

for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
    nm = str(unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d))
    if isinstance(obj, unreal.GroomComponent):
        for key, (g, gb) in groom_targets.items():
            if nm.startswith(key):
                obj.modify()
                obj.set_groom_asset(g)
                obj.set_binding_asset(gb)
                obj.set_editor_property("use_attach_parent_bound", True)
                obj.set_editor_property("relative_location", unreal.Vector(0.0, 0.0, 0.0))
                obj.set_editor_property("relative_rotation", unreal.Rotator(0.0, 0.0, 0.0))
                ga = obj.get_editor_property("groom_asset")
                ba = obj.get_editor_property("binding_asset")
                print(f"Configured {nm}: groom={ga.get_name() if ga else None}, binding={ba.get_name() if ba else None}")
    elif nm == "CharacterMesh0":
        obj.modify()
        obj.set_editor_property("relative_location", unreal.Vector(0.0, 0.0, -90.0))
        obj.set_editor_property("anim_class", abp_base.generated_class())
    elif nm.startswith("M002_Body"):
        obj.modify()
        obj.set_editor_property("anim_class", abp_body.generated_class())
    elif any(nm.startswith(k) for k in ["M002_Top", "M002_Bottom", "M002_Shoes"]):
        obj.modify()
        obj.set_editor_property("anim_class", abp_base.generated_class())

cdo = unreal.get_default_object(bp.generated_class())
mc = cdo.get_editor_property("character_movement")
mc.modify()
mc.set_editor_property("max_walk_speed", 500.0)
mc.set_editor_property("max_acceleration", 2048.0)
mc.set_editor_property("braking_deceleration_walking", 2048.0)
mc.set_editor_property("rotation_rate", unreal.Rotator(0.0, 540.0, 0.0))
mc.set_editor_property("orient_rotation_to_movement", True)

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
saved = eas.save_loaded_asset(bp, only_if_is_dirty=False)
print("FORCE SAVED BP_ThirdPersonCharacter:", saved)

raw = open(r"D:\SektorC\UnrealProject\SektorC\Content\ThirdPerson\Blueprints\BP_ThirdPersonCharacter.uasset", "rb").read()
print("=== Disk .uasset verification ===")
for s in [b"Hair_S_Messy", b"Hair_S_CurlyFade", b"GB_m_002_nrw_FaceMesh_Hair_S_CurlyFade", b"GB_m_002_nrw_FaceMesh_Beard_S_Full", b"GB_m_002_nrw_FaceMesh_Mustache_L_Messy"]:
    print(f"  in .uasset: {s.decode()} -> {s in raw}")
