import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
sm = unreal.load_asset("/Game/SektorC/FabFoliage_GE135/SM_GE135_BlackAlder_Field_01")
bs = sm.get_editor_property("body_setup")
agg = bs.get_editor_property("agg_geom")
s = list(agg.get_editor_property("sphyl_elems"))[0]
P(s.export_text())
P("agg", agg.export_text()[:1500])
e = unreal.KSphylElem()
P("default", e.export_text())
open(r"D:\SektorC\Scripts\ge137\collapi4.txt","w",encoding="utf-8").write("\n".join(OUT))
