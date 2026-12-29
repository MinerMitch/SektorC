
import unreal, json

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary

def inspect_mi(path):
    mi = EAL.load_asset(path)
    if not mi: return None
    parent = mi.get_editor_property("parent")
    res = {"path": path, "parent": parent.get_path_name() if parent else None, "scalars": {}, "vectors": {}, "textures": {}}
    for sp in mi.get_editor_property("scalar_parameter_values"):
        res["scalars"][str(sp.parameter_info.name)] = round(float(sp.parameter_value), 4)
    for vp in mi.get_editor_property("vector_parameter_values"):
        c = vp.parameter_value
        res["vectors"][str(vp.parameter_info.name)] = [round(c.r,3), round(c.g,3), round(c.b,3), round(c.a,3)]
    for tp in mi.get_editor_property("texture_parameter_values"):
        t = tp.parameter_value
        res["textures"][str(tp.parameter_info.name)] = t.get_path_name() if t else None
    return res

def inspect_master(path):
    m = EAL.load_asset(path)
    if not m: return None
    return {
        "path": path,
        "blend_mode": str(m.get_editor_property("blend_mode")),
        "two_sided": bool(m.get_editor_property("two_sided")),
        "scalars": [str(x) for x in MEL.get_scalar_parameter_names(m)],
        "vectors": [str(x) for x in MEL.get_vector_parameter_names(m)],
        "textures": [str(x) for x in MEL.get_texture_parameter_names(m)],
    }

out = {
    "masters": [
        inspect_master("/Game/SektorC/Materials/Foliage/M_Foliage_Bark_Realistic"),
        inspect_master("/Game/SektorC/Materials/Foliage/M_Foliage_Leaf_Realistic"),
    ],
    "instances": [
        inspect_mi("/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Birke"),
        inspect_mi("/Game/SektorC/Materials/Foliage/MI_Bark_Zweige_Winter"),
        inspect_mi("/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Sommer"),
        inspect_mi("/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Winter"),
        inspect_mi("/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Kiefer_Sommer"),
        inspect_mi("/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Kiefer_Winter"),
        inspect_mi("/Game/SektorC/Materials/Foliage/MI_Leaf_Schnee"),
        inspect_mi("/Game/SektorC/Materials/Foliage/MI_Leaf_Laub_Birke_Sommer"),
    ],
    "twig_textures": sorted([a for a in EAL.list_assets("/Game/SektorC", recursive=True) if "Twig" in a or "twig" in a]),
    "sommer_capsules": {}
}

for a in sorted(EAL.list_assets("/Game/SektorC/Foliage/Sommer", recursive=False)):
    sm = EAL.load_asset(a)
    if not isinstance(sm, unreal.StaticMesh): continue
    bs = sm.get_editor_property("body_setup")
    caps = []
    if bs:
        for cap in bs.get_editor_property("agg_geom").get_editor_property("sphyl_elems"):
            c = cap.get_editor_property("center")
            caps.append({
                "center": [round(c.x,1), round(c.y,1), round(c.z,1)],
                "radius": round(float(cap.get_editor_property("radius")), 1),
                "length": round(float(cap.get_editor_property("length")), 1),
            })
    out["sommer_capsules"][sm.get_name()] = caps

print("MAT_JSON_START")
print(json.dumps(out, indent=2))
print("MAT_JSON_END")

