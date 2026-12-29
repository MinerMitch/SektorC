import unreal, re
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
def flush():
    open(r"D:\SektorC\Scripts\ge137\asmcopy2.txt","w",encoding="utf-8").write("\n".join(OUT))
try:
    dst = "/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A"
    sm = unreal.load_asset(dst)
    sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A")
    txt = sk.get_editor_property("nanite_settings").export_text()
    def repl(m):
        return 'MeshObjectPath="%s"' % m.group(1).replace("/SKM_", "/")
    txt2 = re.sub(r'MeshObjectPath="([^"]+)"', repl, txt)
    P("src nodes", len(re.findall("PartIndex=", txt2)), "parts", len(re.findall("MeshObjectPath=", txt2)))
    ns = sm.get_editor_property("nanite_settings")
    try:
        ns.import_text(txt2)
        P("import full ok")
    except Exception as e:
        P("import full err", e)
    sm.set_editor_property("nanite_settings", ns)
    after = sm.get_editor_property("nanite_settings").export_text()
    P("after parts", len(re.findall("MeshObjectPath=", after)), "nodes", len(re.findall("PartIndex=", after)))
    # try struct directly
    try:
        ad = ns.get_editor_property("nanite_assembly_data")
        P("ad", ad.export_text()[:120])
    except Exception as e:
        P("ad err", e)
    # try set assembly via property names
    try:
        names = [n for n in dir(ns) if "assembly" in n.lower()]
        P("names", names)
    except Exception as e:
        P(e)
    flush()
except Exception:
    import traceback
    P(traceback.format_exc())
    flush()
