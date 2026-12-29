
import unreal

DEST_PATH = "/Game/SektorC/Textures/Winter_v2"
specs = [
    ("T_Wiese_Winter_D", True,  unreal.TextureCompressionSettings.TC_DEFAULT),
    ("T_Wiese_Winter_N", False, unreal.TextureCompressionSettings.TC_NORMALMAP),
    ("T_Wiese_Winter_R", False, unreal.TextureCompressionSettings.TC_GRAYSCALE),
    ("T_Wiese_Winter_H", False, unreal.TextureCompressionSettings.TC_GRAYSCALE),
    ("T_Wiese_Schnee_D", True,  unreal.TextureCompressionSettings.TC_DEFAULT),
    ("T_Wiese_Schnee_N", False, unreal.TextureCompressionSettings.TC_NORMALMAP),
    ("T_Wiese_Schnee_R", False, unreal.TextureCompressionSettings.TC_GRAYSCALE),
]

for name, srgb, comp in specs:
    asset_path = f"{DEST_PATH}/{name}"
    tex = unreal.load_asset(asset_path)
    assert tex is not None, f"Missing {asset_path}"
    tex.modify()
    tex.set_editor_property("srgb", srgb)
    tex.set_editor_property("compression_settings", comp)
    tex.set_editor_property("address_x", unreal.TextureAddress.TA_WRAP)
    tex.set_editor_property("address_y", unreal.TextureAddress.TA_WRAP)
    unreal.EditorAssetLibrary.save_asset(asset_path, only_if_is_dirty=False)
    print(f"OK: {name} {tex.blueprint_get_size_x()}x{tex.blueprint_get_size_y()} srgb={tex.get_editor_property('srgb')} comp={tex.get_editor_property('compression_settings')}")

# Check if any StaticMeshActors use grass/wiese/park materials
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()
mat_hits = {}
for a in actors:
    if isinstance(a, unreal.StaticMeshActor):
        smc = a.static_mesh_component
        if not smc:
            continue
        for i in range(smc.get_num_materials()):
            m = smc.get_material(i)
            if m:
                mp = m.get_path_name()
                if any(k in mp.lower() or k in a.get_actor_label().lower() for k in ["wiese", "gras", "grass", "park", "gruen", "green", "meadow", "rasen", "landuse", "landscape", "terrain"]):
                    mat_hits.setdefault(mp, []).append(a.get_actor_label())

print("OTHER_GREEN_MATS:", len(mat_hits))
for k, v in list(mat_hits.items())[:25]:
    print(f"  {k} ({len(v)}x, e.g. {v[:3]})")
