import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
mel = unreal.MaterialEditingLibrary
def dump_mi(path):
    mi = unreal.load_asset(path)
    if not mi:
        P("MISSING", path); return
    P("MI", path, type(mi).__name__)
    try:
        parent = mi.get_editor_property("parent")
        P("  parent", parent.get_path_name() if parent else None)
    except Exception as e:
        P("  parent err", e)
    try:
        for n in mel.get_scalar_parameter_names(mi):
            P("  S", n, mel.get_material_instance_scalar_parameter_value(mi, n))
    except Exception as e:
        P("  scalar err", e)
    try:
        for n in mel.get_static_switch_parameter_names(mi):
            P("  SW", n, mel.get_material_instance_static_switch_parameter_value(mi, n))
    except Exception as e:
        P("  switch err", e)
    try:
        bs = mi.get_editor_property("base_property_overrides")
        P("  two_sided override", bs.get_editor_property("override_two_sided"), bs.get_editor_property("two_sided"))
    except Exception as e:
        P("  twosided err", e)
try:
    sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A")
    mats, slots = unreal.GeometryScript_AssetUtils.get_material_list_from_skeletal_mesh(sk)
    P("SK MATS", [m.get_path_name() if m else None for m in mats], [str(s) for s in slots])
    for L in "ABCD":
        m = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_" + L)
        b = m.get_bounds()
        P("TREE", L, "extent", round(b.box_extent.x), round(b.box_extent.y), round(b.box_extent.z), "origin z", round(b.origin.z))
    for p in ["/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Bark_01",
              "/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Foliage_01",
              "/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Decorations_01",
              "/Game/SektorC/TreeWindFix_GE134/MI_GE134_BlackAlder_Trunk_01",
              "/Game/SektorC/TreeWindFix_GE134/MI_GE134_BlackAlder_TwoSided",
              "/Game/SektorC/FabFoliage_GE135/MI_GE135_BlackAlder_Sapling_TwoSided"]:
        dump_mi(p)
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\mats.txt","w",encoding="utf-8").write("\n".join(OUT))
