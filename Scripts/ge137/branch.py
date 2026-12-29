import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    P([n for n in dir(unreal) if "Instanced" in n and ("Skel" in n or "Skin" in n or "Skeletal" in n)])
    P([n for n in dir(unreal) if "SkinnedMesh" in n or "InstancedSkinned" in n])
    # branch triangle counts via static meshes
    for name in ["Branch_Norway_Spruce_01","Branch_Norway_Spruce_06","Branch_Norway_Spruce_Top_01","Decoration_Norway_Spruce_01","Branch_Norway_Spruce_13"]:
        sm = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Instances/" + name)
        P(name, type(sm).__name__, "tris", sm.get_num_triangles(0), "lods", sm.get_num_lods(), "nanite", sm.get_editor_property("nanite_settings").get_editor_property("enabled"))
        b = sm.get_bounding_box()
        P("  bounds", round(b.min.x), round(b.min.y), round(b.min.z), round(b.max.x), round(b.max.y), round(b.max.z))
        P("  slots", [(str(m.material_slot_name), m.material_interface.get_name() if m.material_interface else None) for m in sm.static_materials])
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\branch.txt","w",encoding="utf-8").write("\n".join(OUT))
