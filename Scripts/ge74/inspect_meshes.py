
import unreal, os, math

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = ues.get_editor_world()

target_labels = [
    "SM_Gebaeude_v6_Glas",
    "SM_Gebaeude_v6_Fassaden_Sockel",
    "SM_Gebaeude_v6_Details_Rinnen",
    "SM_Strassen_Buergersteige_v6",
    "SM_Landmark_Schlossschule",
    "SM_Landmark_Netto",
]

actors_by_lbl = {a.get_actor_label(): a for a in eas.get_all_level_actors()}

print("=== ORIGINAL STATIC MESH MATERIALS vs INSTANCE OVERRIDES ===")
for lbl in target_labels:
    a = actors_by_lbl.get(lbl)
    if not a:
        print("NOT FOUND:", lbl)
        continue
    comp = a.get_components_by_class(unreal.StaticMeshComponent)[0]
    sm = comp.static_mesh
    print(f"\nActor: {lbl} | Mesh: {sm.get_path_name()}")
    for i, smat in enumerate(sm.static_materials):
        orig_m = smat.material_interface
        inst_m = comp.get_material(i)
        orig_ts = "N/A"
        if orig_m:
            base = orig_m.get_base_material()
            orig_ts = f"base={base.get_name()}(ts={base.get_editor_property('two_sided')})"
            if isinstance(orig_m, unreal.MaterialInstance):
                bpo = orig_m.get_editor_property("base_property_overrides")
                if bpo.get_editor_property("override_two_sided"):
                    orig_ts += f"[OV_TS={bpo.get_editor_property('two_sided')}]"
        inst_ts = "N/A"
        if inst_m:
            base2 = inst_m.get_base_material()
            inst_ts = f"{inst_m.get_name()}->base={base2.get_name()}(ts={base2.get_editor_property('two_sided')})"
        print(f"  [{i}] {smat.material_slot_name}: ORIG={orig_m.get_name() if orig_m else None} ({orig_ts}) | CUR={inst_ts}")

# Check texture settings for normal maps used in Winter_v2
print("\n=== NORMAL MAP TEXTURES CHECK ===")
tex_paths = [
    "/Game/SektorC/Textures/Winter_v2/T_Bordstein_Granit_N",
    "/Game/SektorC/Textures/Winter_v2/T_Schnee_Dick_N",
]
# Also collect NormalTex from MI_Geb6_*
eal = unreal.EditorAssetLibrary
for ap in sorted(eal.list_assets("/Game/SektorC/Materials/Winter_v2", recursive=True)):
    a = unreal.load_asset(ap)
    if isinstance(a, unreal.MaterialInstanceConstant):
        for tp in a.texture_parameter_values:
            if "Norm" in str(tp.parameter_info.name) and tp.parameter_value:
                p = tp.parameter_value.get_path_name().split(".")[0]
                if p not in tex_paths:
                    tex_paths.append(p)

for tp in tex_paths:
    t = unreal.load_asset(tp)
    if t:
        print(f"  {t.get_name()}: comp={t.compression_settings}, srgb={t.srgb}, flip_green={t.flip_green_channel}")

# Check source files / scripts for Gebaeude_v6 and Strassen_Buergersteige_v6 if any
print("\n=== MESH IMPORT DATA ===")
for lbl in ["SM_Gebaeude_v6_Glas", "SM_Gebaeude_v6_Fassaden_Sockel", "SM_Strassen_Buergersteige_v6"]:
    a = actors_by_lbl.get(lbl)
    if not a: continue
    sm = a.get_components_by_class(unreal.StaticMeshComponent)[0].static_mesh
    aid = sm.get_editor_property("asset_import_data")
    print(f"  {lbl}: source={aid.get_first_filename() if aid else 'None'}")
