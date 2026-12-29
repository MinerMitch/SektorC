
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"D:\SektorC\Scripts\ge130\cro_src.fbx")
me=[o for o in bpy.context.scene.objects if o.type=="MESH"][0].data
print("uv layers", [(u.name, len(u.data)) for u in me.uv_layers])
for u in me.uv_layers:
    uv=np.array([d.uv[:] for d in u.data]); print(u.name, uv.min(0), uv.max(0), uv[:6])
