import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"C:\Users\heini\ge131b_stage\haus05.fbx")
for o in bpy.context.scene.objects:
    if o.type!="MESH": continue
    me=o.data
    print(o.name, len(me.vertices), len(me.polygons), [m.name if m else None for m in me.materials], o.matrix_world)
    for p in me.polygons:
        vs=[me.vertices[i].co for i in p.vertices]
        zs=[v.z for v in vs]
        mat=me.materials[p.material_index].name if me.materials[p.material_index] else None
        if max(zs)>1300 or p.material_index in (3,4):
            print("  f", p.index, p.material_index, mat, "n", tuple(round(c,2) for c in p.normal), [(round(v.x),round(v.y),round(v.z)) for v in vs])

