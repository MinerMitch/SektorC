
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"D:\SektorC\Scripts\ge130\cro_bool.fbx")
for o in bpy.context.scene.objects:
    if o.type=="MESH":
        co=[v.co[:] for v in o.data.vertices]
        xs=[c[0] for c in co]; print(o.name, o.matrix_world[0][0], min(xs), max(xs), bpy.context.scene.unit_settings.scale_length)
