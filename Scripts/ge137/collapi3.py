import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
for n in ["KSphylElem", "SphylElem", "KAggregateGeom", "BodySetup"]:
    P(n, hasattr(unreal, n))
if hasattr(unreal, "KSphylElem"):
    e = unreal.KSphylElem()
    P([x for x in dir(e) if not x.startswith("_")])
    try:
        P(e)
    except Exception as ex:
        P(ex)
sm = unreal.load_asset("/Game/SektorC/FabFoliage_GE135/SM_GE135_BlackAlder_Field_01")
bs = sm.get_editor_property("body_setup")
agg = bs.get_editor_property("agg_geom")
P("alder sphyl", len(agg.get_editor_property("sphyl_elems")), "convex", len(agg.get_editor_property("convex_elems")), "box", len(agg.get_editor_property("box_elems")))
for s in list(agg.get_editor_property("sphyl_elems"))[:3]:
    P(" sphyl", s)
for s in list(agg.get_editor_property("box_elems"))[:2]:
    P(" box", s)
open(r"D:\SektorC\Scripts\ge137\collapi3.txt","w",encoding="utf-8").write("\n".join(OUT))
