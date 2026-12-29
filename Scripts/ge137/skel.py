import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A")
    P("class", sk.get_class().get_name())
    props = [p for p in dir(sk) if not p.startswith("_")]
    P("nanite props", [p for p in props if "nanite" in p.lower() or "assembly" in p.lower()])
    for p in ["nanite_settings"]:
        try:
            ns = sk.get_editor_property(p)
            P(p, ns)
            P("ns dir", [x for x in dir(ns) if "assembly" in x.lower() or "nanite" in x.lower() or x in ("enabled",)])
            try:
                P("export", ns.export_text()[:3000])
            except Exception as e:
                P("export err", e)
        except Exception as e:
            P(p, "err", e)
    # try editor asset subsystem tags
    try:
        tags = unreal.EditorAssetLibrary.get_tag_values("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A")
        P("tags", tags)
    except Exception as e:
        P("tags err", e)
    P("geom funcs", [x for x in dir(unreal.GeometryScript_AssetUtils) if "skel" in x.lower() or "static" in x.lower() or "assembly" in x.lower()])
    P("newasset", [x for x in dir(unreal.GeometryScript_NewAssetUtils) if not x.startswith("_")])
    # branch static mesh nanite?
    b = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Instances/Branch_Norway_Spruce_01")
    P("branch class", b.get_class().get_name() if b else None)
    if b:
        try:
            P("branch nanite", b.get_editor_property("nanite_settings").export_text()[:1500])
        except Exception as e:
            P("branch nanite err", e)
        P("branch lods", b.get_num_lods(), "tris0", b.get_num_triangles(0))
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\skel.txt","w",encoding="utf-8").write("\n".join(OUT))
