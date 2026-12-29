
import unreal

eas = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)

bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
bp.modify()

g_beard = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Beard_S_Full")
gb_beard = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Beard_S_Full")
g_mustache = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Mustache_L_Messy")
gb_mustache = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Mustache_L_Messy")
print("Loaded:", g_beard, gb_beard, g_mustache, gb_mustache)
print("set_groom_asset doc:", unreal.GroomComponent.set_groom_asset.__doc__)
print("set_binding_asset doc:", unreal.GroomComponent.set_binding_asset.__doc__)

targets = {
    "M002_Beard": (g_beard, gb_beard),
    "M002_Mustache": (g_mustache, gb_mustache),
}

for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
    nm = str(unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d))
    if isinstance(obj, unreal.GroomComponent):
        for key, (g, gb) in targets.items():
            if nm.startswith(key):
                obj.modify()
                # Reset groom first, then set groom + binding
                obj.set_groom_asset(None)
                obj.set_groom_asset(g)
                obj.set_binding_asset(gb)
                ga = obj.get_editor_property("groom_asset")
                ba = obj.get_editor_property("binding_asset")
                print(f"After reset+set {nm}: groom={ga.get_name() if ga else None}, binding={ba.get_name() if ba else None}")

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eas.save_loaded_asset(bp, only_if_is_dirty=False)

raw = open(r"D:\SektorC\UnrealProject\SektorC\Content\ThirdPerson\Blueprints\BP_ThirdPersonCharacter.uasset", "rb").read()
print("=== Disk .uasset verification ===")
for s in [b"Hair_S_Messy", b"Hair_S_CurlyFade", b"GB_m_002_nrw_FaceMesh_Hair_S_CurlyFade", b"GB_m_002_nrw_FaceMesh_Beard_S_Full", b"GB_m_002_nrw_FaceMesh_Mustache_L_Messy"]:
    print(f"  in .uasset: {s.decode()} -> {s in raw}")
