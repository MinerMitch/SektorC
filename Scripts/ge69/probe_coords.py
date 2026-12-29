
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"D:\SektorC\Assets\Strassen_v6\models\SM_Strassen_Buergersteige_v6.fbx")
for obj in bpy.data.objects:
    if obj.type == 'MESH':
        me = obj.data
        xs = [v.co.x for v in me.vertices]
        ys = [v.co.y for v in me.vertices]
        zs = [v.co.z for v in me.vertices]
        print(f"BLENDER BUERGERSTEIG: X=[{min(xs):.2f}..{max(xs):.2f}] Y=[{min(ys):.2f}..{max(ys):.2f}] Z=[{min(zs):.2f}..{max(zs):.2f}] scale={tuple(obj.scale)}")
        # Find curb faces (MAT_Bordstein_Granit) near Salzstrasse lamp 5: UE (-38733.3, 7223.6, 2179.0) -> meters (-387.33, +/-72.24, 21.79)
        hits_posY = 0
        hits_negY = 0
        sample_p = None
        for p in me.polygons:
            if me.materials[p.material_index].name == 'MAT_Bordstein_Granit':
                c = p.center
                if abs(c.x - (-387.33)) < 10.0 and abs(c.y - 72.24) < 10.0:
                    hits_posY += 1
                    sample_p = (c.x, c.y, c.z, p.normal.x, p.normal.y, p.normal.z)
                if abs(c.x - (-387.33)) < 10.0 and abs(c.y - (-72.24)) < 10.0:
                    hits_negY += 1
                    if not sample_p:
                        sample_p = (c.x, c.y, c.z, p.normal.x, p.normal.y, p.normal.z)
        print(f"  Near Salzstrasse lamp5: hits_posY={hits_posY}, hits_negY={hits_negY}, sample={sample_p}")

