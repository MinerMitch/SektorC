import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
mel = unreal.MaterialEditingLibrary
try:
    for path in ["/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Bark_01",
                 "/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Foliage_01"]:
        mi = unreal.load_asset(path)
        P("==", path, type(mi).__name__)
        try:
            P(" parent prop", mi.get_editor_property("parent"))
        except Exception as e:
            P(" parent err", e)
        base = mi.get_base_material()
        P(" base", base.get_path_name() if base else None)
        if base:
            P(" base two sided", base.get_editor_property("two_sided"), "blend", base.get_editor_property("blend_mode"))
        for label, fn in [("S", mel.get_scalar_parameter_names), ("V", mel.get_vector_parameter_names), ("SW", mel.get_static_switch_parameter_names), ("T", mel.get_texture_parameter_names)]:
            try:
                names = fn(mi)
                for n in names:
                    val = None
                    try:
                        if label == "S":
                            val = mel.get_material_instance_scalar_parameter_value(mi, n)
                        elif label == "SW":
                            val = mel.get_material_instance_static_switch_parameter_value(mi, n)
                    except Exception:
                        pass
                    P(" ", label, n, val)
            except Exception as e:
                P(" ", label, "err", e)
    # dependencies
    deps = unreal.EditorAssetLibrary.find_package_referencers_for_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Foliage_01", False)
    P("refs", deps[:10])
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\mats2.txt","w",encoding="utf-8").write("\n".join(OUT))
