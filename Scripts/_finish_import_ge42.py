import sys, time, json
sys.path.insert(0, r"D:\Epic Games\UE_5.9\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as re

remote = re.RemoteExecution()
remote.start()
found = None
for _ in range(15):
    if remote.remote_nodes:
        found = remote.remote_nodes[0]
        break
    time.sleep(0.5)
remote.open_command_connection(found['node_id'])

ue_code = r"""
import unreal, os, json

samples = [
    '/Game/SektorC/Materials/Environment/MI_Env_Strassen',
    '/Game/SektorC/Materials/Environment/MI_Env_Wege',
    '/Game/SektorC/Materials/Environment/MI_Env_Gleise_Parkeisenbahn',
    '/Game/SektorC/Materials/Environment/MI_Env_Daecher',
    '/Game/SektorC/Materials/Environment/MI_Env_Daecher_Schiefer',
    '/Game/SektorC/Materials/Environment/MI_Env_Fenster',
    '/Game/SektorC/Materials/Environment/MI_Env_Schaufenster',
    '/Game/SektorC/Materials/Environment/MI_Env_UP_216_196_150',
    '/Game/SektorC/Materials/Environment/MI_Env_EG_216_196_150',
    '/Game/SektorC/Materials/Environment/MI_Env_Salzstrasse_37_Unterschlupf',
    '/Game/SektorC/Materials/Foliage/MI_Bark_Rinde_Birke',
    '/Game/SektorC/Materials/Foliage/MI_Leaf_Laub_Linde_Sommer',
]
mi_info = {}
for s in samples:
    mi = unreal.load_asset(s)
    if mi:
        mi_info[s.split('/')[-1]] = {
            'parent': mi.parent.get_name() if mi.parent else None,
            'scalars': {str(x.parameter_info.name): round(float(x.parameter_value), 4) for x in mi.scalar_parameter_values},
            'vectors': {str(x.parameter_info.name): [round(x.parameter_value.r,3), round(x.parameter_value.g,3), round(x.parameter_value.b,3)] for x in mi.vector_parameter_values},
            'textures': {str(x.parameter_info.name): (x.parameter_value.get_name() if x.parameter_value else None) for x in mi.texture_parameter_values},
        }

sm_info = {}
for p in [
    '/Game/SektorC/Environment/SM_Karte_v5_Gebaeude',
    '/Game/SektorC/Environment/SM_Karte_v5_Strassen_Wege_Gleise',
    '/Game/SektorC/Foliage/Sommer/SM_Baum_Linde_Sommer',
]:
    sm = unreal.load_asset(p)
    if sm:
        ns = sm.get_editor_property('nanite_settings')
        sm_info[p.split('/')[-1]] = {
            'nanite': bool(ns.enabled),
            'tris': sm.get_num_triangles(0),
            'mats': len(sm.static_materials),
        }

dest_path = "/Game/SektorC/Materials/Textures/PBR_Real"
ar = unreal.AssetRegistryHelpers.get_asset_registry()
assets = ar.get_assets_by_path(dest_path, recursive=False)
configured = 0
for a in assets:
    full = str(a.package_name)
    name = str(a.asset_name)
    tex = unreal.load_asset(full)
    if not tex: continue
    if name.endswith('_diff'):
        tex.set_editor_property('srgb', True)
        tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_DEFAULT)
    elif name.endswith('_nor_dx'):
        tex.set_editor_property('srgb', False)
        tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property('flip_green_channel', False)
    else:
        tex.set_editor_property('srgb', False)
        tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_GRAYSCALE)
    unreal.EditorAssetLibrary.save_loaded_asset(tex, only_if_is_dirty=False)
    configured += 1

print("RESULT_JSON_START")
print(json.dumps({
    'configured_total': configured,
    'sm_info': sm_info,
    'mi_info': mi_info,
}, indent=2))
print("RESULT_JSON_END")
"""

res = remote.run_command(ue_code, exec_mode=re.MODE_EXEC_FILE)
for o in res.get('output', []):
    print(o.get('output', ''))
if not res.get('success', False):
    print("ERR:", res.get('result'))
remote.close_command_connection()
remote.stop()