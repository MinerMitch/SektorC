
import unreal, os

SRC_DIR = r"D:\SektorC\Import\Winter_v2\Wiese"
DEST_PATH = "/Game/SektorC/Textures/Winter_v2"

specs = [
    ("T_Wiese_Winter_D.png", True,  unreal.TextureCompressionSettings.TC_DEFAULT),
    ("T_Wiese_Winter_N.png", False, unreal.TextureCompressionSettings.TC_NORMALMAP),
    ("T_Wiese_Winter_R.png", False, unreal.TextureCompressionSettings.TC_GRAYSCALE),
    ("T_Wiese_Winter_H.png", False, unreal.TextureCompressionSettings.TC_GRAYSCALE),
    ("T_Wiese_Schnee_D.png", True,  unreal.TextureCompressionSettings.TC_DEFAULT),
    ("T_Wiese_Schnee_N.png", False, unreal.TextureCompressionSettings.TC_NORMALMAP),
    ("T_Wiese_Schnee_R.png", False, unreal.TextureCompressionSettings.TC_GRAYSCALE),
]

tasks = []
for fname, srgb, comp in specs:
    task = unreal.AssetImportTask()
    task.filename = os.path.join(SRC_DIR, fname)
    task.destination_path = DEST_PATH
    task.destination_name = os.path.splitext(fname)[0]
    task.replace_existing = True
    task.automated = True
    task.save = False
    tasks.append(task)

unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

for fname, srgb, comp in specs:
    name = os.path.splitext(fname)[0]
    asset_path = f"{DEST_PATH}/{name}"
    tex = unreal.load_asset(asset_path)
    assert tex is not None, f"Failed to import {asset_path}"
    tex.set_editor_property("srgb", srgb)
    tex.set_editor_property("compression_settings", comp)
    tex.set_editor_property("address_x", unreal.TextureAddress.TA_WRAP)
    tex.set_editor_property("address_y", unreal.TextureAddress.TA_WRAP)
    tex.post_edit_change()
    print(f"IMPORTED: {asset_path} size={tex.blueprint_get_size_x()}x{tex.blueprint_get_size_y()} srgb={tex.srgb} comp={tex.compression_settings}")
