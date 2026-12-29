
import bpy, mathutils

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"D:\SektorC\Assets\Strassen_v6\models\SM_Strassen_Fahrbahn_v6.fbx")
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        me = obj.data
        uvs = me.uv_layers.active.data if me.uv_layers.active else None
        print(f"FAHRBAHN MESH: {obj.name}, verts={len(me.vertices)}, polys={len(me.polygons)}, mats={[m.name for m in me.materials]}")
        if uvs:
            us = [u.uv.x for u in uvs[:5000]]
            vs = [u.uv.y for u in uvs[:5000]]
            print(f"  UV sample (first 5k): U=[{min(us):.3f}..{max(us):.3f}], V=[{min(vs):.3f}..{max(vs):.3f}]")
            # Check per-poly UV span
            u_spans = []
            v_spans = []
            for p in me.polygons[:500]:
                pu = [uvs[li].uv.x for li in p.loop_indices]
                pv = [uvs[li].uv.y for li in p.loop_indices]
                u_spans.append(max(pu)-min(pu))
                v_spans.append(max(pv)-min(pv))
            print(f"  Poly UV span median: dU={sorted(u_spans)[len(u_spans)//2]:.3f}, dV={sorted(v_spans)[len(v_spans)//2]:.3f}")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"D:\SektorC\Assets\Strassen_v6\models\SM_Strassen_Buergersteige_v6.fbx")
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        me = obj.data
        mat_counts = {}
        for p in me.polygons:
            mn = me.materials[p.material_index].name if p.material_index < len(me.materials) else "None"
            mat_counts[mn] = mat_counts.get(mn, 0) + 1
        print(f"BUERGERSTEIG MESH: {obj.name}, verts={len(me.vertices)}, polys={len(me.polygons)}, mat_counts={mat_counts}")

