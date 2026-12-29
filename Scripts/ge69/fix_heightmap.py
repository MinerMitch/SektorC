
import bpy, os
import numpy as np

OUT_TEX_DIR = r"D:\SektorC\Assets\Winter_v2\Textures"
hm_path = r"D:\SektorC\Assets\01_Landscape_und_Setup\01_Landscape\schlossberg_heightmap_1009.png"
img_hm = bpy.data.images.load(hm_path)
img_hm.colorspace_settings.name = 'Non-Color'
w_hm, h_hm = img_hm.size
pix = np.array(img_hm.pixels[:], dtype=np.float32).reshape((h_hm, w_hm, 4))
h01 = pix[:, :, 0]
ue_z = 2000.0 + (h01 * 65535.0 - 32768.0) * (12.5 / 128.0)
salz_z = ue_z[h_hm - 1 - 439, 374]
kirche_z = ue_z[h_hm - 1 - 331, 610]
print(f"HEIGHTMAP VERIFY: Salzstrasse37_Z={salz_z:.1f}cm (expected ~2003), Schlosskirche_Z={kirche_z:.1f}cm (expected ~2048), minZ={ue_z.min():.1f}, maxZ={ue_z.max():.1f}")

# Normalize linearly over [-400 .. +4600] cm (5000 cm range)
z_norm = np.clip((ue_z - (-400.0)) / 5000.0, 0.0, 1.0)
out_rgba = np.ones((h_hm, w_hm, 4), dtype=np.float32)
out_rgba[:, :, 0] = z_norm
out_rgba[:, :, 1] = z_norm
out_rgba[:, :, 2] = z_norm
out_img = bpy.data.images.new("T_TerrainHeight_1009", width=w_hm, height=h_hm, alpha=False)
out_img.colorspace_settings.name = 'Non-Color'
out_img.pixels.foreach_set(out_rgba.ravel())
out_img.filepath_raw = os.path.join(OUT_TEX_DIR, "T_TerrainHeight_1009.png")
out_img.file_format = 'PNG'
out_img.save()
print("SAVED FIXED HEIGHTMAP:", out_img.filepath_raw)

