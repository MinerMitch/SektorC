import sys, time, json
sys.path.insert(0, r"D:\Epic Games\UE_5.9\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as re

remote = re.RemoteExecution()
remote.start()
found = None
for _ in range(25):
    if remote.remote_nodes:
        found = remote.remote_nodes[0]
        break
    time.sleep(1)

if not found:
    print("REMOTE_NOT_READY")
    remote.stop()
    sys.exit(0)

remote.open_command_connection(found['node_id'])

ue_code = r"""
import unreal, json

ar = unreal.AssetRegistryHelpers.get_asset_registry()
mat_assets = ar.get_assets_by_path('/Game/SektorC/Materials', recursive=True)
mats, mis, texs = [], [], []
for a in mat_assets:
    cls = str(a.asset_class_path.asset_name)
    p = str(a.package_name)
    if cls == 'Material': mats.append(p)
    elif cls == 'MaterialInstanceConstant': mis.append(p)
    elif cls == 'Texture2D': texs.append(p)

# Static meshes under /Game/SektorC
all_assets = ar.get_assets_by_path('/Game/SektorC', recursive=True)
sms = []
for a in all_assets:
    if str(a.asset_class_path.asset_name) == 'StaticMesh':
        p = str(a.package_name)
        if 'Karte_v5' in p or 'Baum' in p or 'Tree' in p or 'Vegetation' in p or 'Foliage' in p or 'Busch' in p or 'Strauch' in p:
            sms.append(p)

info = {
    'materials': sorted(mats),
    'mi_count': len(mis),
    'mis_bark': sorted([m for m in mis if 'MI_Bark' in m]),
    'mis_leaf': sorted([m for m in mis if 'MI_Leaf' in m]),
    'mis_env_other': sorted([m for m in mis if 'MI_Bark' not in m and 'MI_Leaf' not in m]),
    'tex_count': len(texs),
    'candidate_sms': sorted(sms)[:40],
    'candidate_sms_total': len(sms),
    'sample_mi_params': {},
}

samples = [
    '/Game/SektorC/Materials/MI_Env_Strassen',
    '/Game/SektorC/Materials/MI_Env_Wege',
    '/Game/SektorC/Materials/MI_Env_Gleise_Parkeisenbahn',
    '/Game/SektorC/Materials/MI_Env_Daecher',
    '/Game/SektorC/Materials/MI_Env_Fenster',
    '/Game/SektorC/Materials/MI_Env_Schaufenster',
]
for prefix in ['MI_Env_OG_', 'MI_Env_EG_', 'MI_Bark_', 'MI_Leaf_']:
    for m in sorted(mis):
        if prefix in m:
            samples.append(m)
            break

for s in samples:
    if unreal.EditorAssetLibrary.does_asset_exist(s):
        mi = unreal.EditorAssetLibrary.load_asset(s)
        info['sample_mi_params'][s] = {
            'parent': mi.parent.get_path_name() if mi.parent else None,
            'scalars': {str(x.parameter_info.name): round(float(x.parameter_value), 4) for x in mi.scalar_parameter_values},
            'vectors': {str(x.parameter_info.name): [round(x.parameter_value.r,3), round(x.parameter_value.g,3), round(x.parameter_value.b,3)] for x in mi.vector_parameter_values},
            'textures': {str(x.parameter_info.name): (x.parameter_value.get_path_name() if x.parameter_value else None) for x in mi.texture_parameter_values},
        }

# Check Nanite on Karte_v5 meshes
nanite_info = {}
for p in sorted(sms):
    if 'Karte_v5' in p:
        sm = unreal.EditorAssetLibrary.load_asset(p)
        if sm:
            ns = sm.get_editor_property('nanite_settings')
            nanite_info[p] = {'enabled': bool(ns.enabled), 'num_tris': sm.get_num_triangles(0)}
info['karte_nanite'] = nanite_info

# Check CVars
cvars = {}
for cv in ['r.DynamicGlobalIlluminationMethod', 'r.ReflectionMethod', 'r.Shadow.Virtual.Enable', 'r.AntiAliasingMethod', 'r.Nanite.AllowTessellation', 'r.Nanite.Tessellation']:
    try:
        cvars[cv] = unreal.SystemLibrary.get_console_variable_int_value(cv)
    except Exception as e:
        cvars[cv] = str(e)
info['cvars'] = cvars

print("JSON_START")
print(json.dumps(info, indent=2))
print("JSON_END")
"""

res = remote.run_command(ue_code, exec_mode=re.MODE_EXEC_FILE)
for o in res.get('output', []):
    print(o.get('output', ''))
if not res.get('success', False):
    print("ERR:", res.get('result'))
remote.close_command_connection()
remote.stop()