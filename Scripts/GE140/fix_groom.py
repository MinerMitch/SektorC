
import unreal

eas = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)

print("=== GroomComponent methods with bind/groom ===")
for m in dir(unreal.GroomComponent):
    if any(k in m.lower() for k in ["bind", "groom", "attach"]):
        print(" ", m)

# Check binding assets themselves
for p in [
    "/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Hair_S_Messy",
    "/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Hair_S_CurlyFade",
    "/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Beard_S_Full",
    "/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Mustache_L_Messy",
]:
    gb = eas.load_asset(p)
    if gb:
        g = gb.get_editor_property("groom")
        tsm = gb.get_editor_property("target_skeletal_mesh")
        print(f"Binding {p}:\n  groom={g.get_path_name() if g else None}\n  target_skel_mesh={tsm.get_path_name() if tsm else None}")

# Check BP_ThirdPersonCharacter GroomComponents right now
bp = eas.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter")
bindings_map = {
    "M002_Hair": (
        eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Hair_S_Messy"),
        eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Hair_S_Messy"),
    ),
    "M002_Beard": (
        eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Beard_S_Full"),
        eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Beard_S_Full"),
    ),
    "M002_Mustache": (
        eas.load_asset("/Game/CitySampleCrowd/Character/Male/m_002/Hair/Hair/Mustache_L_Messy"),
        eas.load_asset("/Game/CitySampleCrowd/Character/Male/GroomBindings/GB_m_002_nrw_FaceMesh_Mustache_L_Messy"),
    ),
}

for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
    name = str(unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d))
    if isinstance(obj, unreal.GroomComponent):
        print(f"Before {name}: groom={obj.get_editor_property('groom_asset')}, binding={obj.get_editor_property('binding_asset')}")
        for key, (g, gb) in bindings_map.items():
            if name.startswith(key):
                # Check if gb's groom matches g! If not, use gb's groom!
                gb_groom = gb.get_editor_property("groom")
                use_groom = gb_groom if gb_groom else g
                obj.set_groom_asset(use_groom)
                obj.set_binding_asset(gb)
                print(f"  After set_groom_asset + set_binding_asset on {name}: groom={obj.get_editor_property('groom_asset')}, binding={obj.get_editor_property('binding_asset')}")

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eas.save_loaded_asset(bp)

# Re-check after compile!
print("=== After compile & save ===")
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d)
    name = str(unreal.SubobjectDataBlueprintFunctionLibrary.get_display_name(d))
    if isinstance(obj, unreal.GroomComponent):
        print(f"  {name}: groom={obj.get_editor_property('groom_asset')}, binding={obj.get_editor_property('binding_asset')}")
