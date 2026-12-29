import unreal, re
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    sm = unreal.load_asset("/Game/SektorC/FabFoliage_GE137/SM_GE137_NorwaySpruce_A")
    txt = sm.get_editor_property("nanite_settings").export_text()
    paths = re.findall(r'MeshObjectPath="([^"]+)"', txt)
    for p in paths:
        a = unreal.load_asset(p)
        P(p, "=>", a.get_class().get_name() if a else None)
    P("nodes", len(re.findall("PartIndex=", txt)))
    # compare skeletal part class
    sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Instances/SKM_Branch_Norway_Spruce_Top_01")
    P("skm class", sk.get_class().get_name() if sk else None)
    # look for assembly build functions
    P("sms methods", [m for m in dir(unreal.StaticMeshEditorSubsystem) if "nanite" in m.lower() or "assembly" in m.lower() or "build" in m.lower()])
    P("unreal assembly", [m for m in dir(unreal) if "assembly" in m.lower() or "nanite" in m.lower()][:80])
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\asmpaths.txt","w",encoding="utf-8").write("\n".join(OUT))
