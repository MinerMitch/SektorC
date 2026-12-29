import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    names = [n for n in dir(unreal) if "assembl" in n.lower() or "nanite" in n.lower()]
    P("TYPES", names)
    sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A")
    props = [n for n in dir(sk) if "assembl" in n.lower() or "nanite" in n.lower()]
    P("SK", props)
    try:
        ns = sk.get_editor_property("nanite_settings")
        P("nanite settings", ns)
        P("nanite dir", [n for n in dir(ns) if not n.startswith("_")])
    except Exception as e:
        P("ns err", e)
    # try editor properties containing assembly
    for cand in ["nanite_assembly_data", "assembly_data", "nanite_settings"]:
        try:
            v = sk.get_editor_property(cand)
            P("prop", cand, v)
        except Exception as e:
            P("prop", cand, "ERR", str(e)[:160])
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\asm.txt","w",encoding="utf-8").write("\n".join(OUT))
