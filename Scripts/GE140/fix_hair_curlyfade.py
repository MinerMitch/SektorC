
import unreal

eas = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)

bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
g_hair = eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Hair_S_CurlyFade")
gb_hair = eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Hair_S_CurlyFade")

for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
    nm = str(unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d))
    if isinstance(obj, unreal.GroomComponent) and nm.startswith("M002_Hair"):
        obj.set_groom_asset(g_hair)
        obj.set_binding_asset(gb_hair)
        print("Updated M002_Hair ->", obj.get_editor_property("groom_asset"), obj.get_editor_property("binding_asset"))

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eas.save_loaded_asset(bp)
print("Saved BP_ThirdPersonCharacter with Hair_S_CurlyFade!")
