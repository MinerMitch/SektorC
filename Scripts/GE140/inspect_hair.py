
import unreal

eas = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)

for name in ["Hair_S_Messy", "Hair_S_CurlyFade", "Beard_S_Full", "Mustache_L_Messy"]:
    gb_path = f"/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_{name}"
    g_path = f"/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/{name}"
    gb = eas.load_asset(gb_path)
    g = eas.load_asset(g_path)
    print(f"=== {name} ===")
    if gb:
        for prop in ["groom_binding_type", "groom", "source_skeletal_mesh", "target_skeletal_mesh", "num_interpolation_points", "matching_section"]:
            try:
                print(f"  gb.{prop} = {gb.get_editor_property(prop)}")
            except Exception as e:
                print(f"  gb.{prop} err: {e}")
    if g:
        try:
            print(f"  g.hair_groups_info = {g.get_editor_property('hair_groups_info')}")
            print(f"  g.hair_groups_materials = {g.get_editor_property('hair_groups_materials')}")
        except Exception as e:
            print("  g props err:", e)

# Also check M002_Hair component properties in BP_ThirdPersonCharacter (relative_location, attach_parent, etc.)
bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
print("\n=== BP_ThirdPersonCharacter Groom transforms ===")
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
    nm = str(unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d))
    if isinstance(obj, unreal.GroomComponent) or "Face" in nm:
        print(f"  {nm}: rel_loc={obj.get_editor_property('relative_location')}, rel_rot={obj.get_editor_property('relative_rotation')}, rel_scale={obj.get_editor_property('relative_scale3d')}")
