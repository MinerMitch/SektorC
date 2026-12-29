import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    total_est = 0
    counts = {0:1,1:20,2:21,3:16,4:21,5:24,6:16,7:39,8:41,9:132,10:545,11:542,12:548}
    names = ["Branch_Norway_Spruce_Top_01","Branch_Norway_Spruce_01","Branch_Norway_Spruce_02","Branch_Norway_Spruce_03","Branch_Norway_Spruce_04","Branch_Norway_Spruce_05","Branch_Norway_Spruce_06","Branch_Norway_Spruce_10","Branch_Norway_Spruce_11","Branch_Norway_Spruce_13","Branch_Norway_Spruce_Hanging_03","Branch_Norway_Spruce_Hanging_02","Branch_Norway_Spruce_Hanging_01"]
    for i, name in enumerate(names):
        sm = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Instances/" + name)
        tris = sm.get_num_triangles(0)
        total_est += tris * counts[i]
        b = sm.get_bounding_box()
        P(name, "tris", tris, "size", round(b.max.x-b.min.x), round(b.max.y-b.min.y), round(b.max.z-b.min.z))
    P("estimated branch tris", total_est)
    P("append", [m for m in dir(unreal.GeometryScript_MeshEdits) if "append" in m.lower()] if hasattr(unreal, "GeometryScript_MeshEdits") else "no meshedits")
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\branch2.txt","w",encoding="utf-8").write("\n".join(OUT))
