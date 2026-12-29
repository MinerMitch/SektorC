
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"D:\SektorC\Scripts\ge130\cro_src.fbx")
for o in bpy.context.scene.objects:
    print(o.name, o.type, o.matrix_world)
    if o.type=="MESH":
        me=o.data
        print(" verts", len(me.vertices), "polys", len(me.polygons), "loops", len(me.loops), "uv", [u.name for u in me.uv_layers], "mats", [m.name if m else None for m in me.materials])
        co=np.array([v.co[:] for v in me.vertices])
        print(" bounds", co.min(0), co.max(0))
        z=np.load(r"D:\SektorC\Scripts\ge130\roadverts.npz")
        CV=z["CRO_NWO_Roads_Overlay_V"]
        print(" json bounds", CV.min(0), CV.max(0), len(CV))
        print(" tri idx sample", [tuple(p.vertices) for p in me.polygons[:3]], z["CRO_NWO_Roads_Overlay_T"][:3])
        print(" co sample", co[:3])
        print(" mat idx", np.bincount([p.material_index for p in me.polygons]))
