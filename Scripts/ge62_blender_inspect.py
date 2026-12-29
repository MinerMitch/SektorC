
import bpy, os, glob, json
from mathutils import Vector

models_dir = r"D:\SektorC\Assets\Foliage_UltraHD\models"
files = sorted(glob.glob(os.path.join(models_dir, "SM_*_Sommer.fbx")))
report = []

for fpath in files:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fpath)
    objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    info = {"file": os.path.basename(fpath), "objects": []}
    for o in objs:
        me = o.data
        slot_faces = {}
        for i, mat in enumerate(me.materials):
            slot_faces[i] = {"name": mat.name if mat else "None", "polys": 0, "tris": 0}
        for p in me.polygons:
            s = slot_faces.setdefault(p.material_index, {"name": f"slot_{p.material_index}", "polys": 0, "tris": 0})
            s["polys"] += 1
            s["tris"] += max(1, len(p.vertices) - 2)
        # world bounds
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = [round(min(p[i] for p in pts), 3) for i in range(3)]
        mx = [round(max(p[i] for p in pts), 3) for i in range(3)]
        info["objects"].append({
            "name": o.name,
            "verts": len(me.vertices),
            "polys": len(me.polygons),
            "scale": [round(x, 4) for x in o.scale],
            "min": mn,
            "max": mx,
            "slots": list(slot_faces.values()),
        })
    report.append(info)

print("BLENDER_INSPECT_START")
print(json.dumps(report, indent=2))
print("BLENDER_INSPECT_END")

