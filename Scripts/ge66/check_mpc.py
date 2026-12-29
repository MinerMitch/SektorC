import unreal
mpc = unreal.load_asset('/Game/SektorC/Materials/MPC_SnowTracks')
if mpc:
    print('MPC_SCALARS:', [p.get_editor_property('parameter_name') for p in mpc.get_editor_property('scalar_parameters')])
    print('MPC_VECTORS:', [p.get_editor_property('parameter_name') for p in mpc.get_editor_property('vector_parameters')])
# Also check exact expression list of M_Strassen_v6_PBR to see how RT_SnowTracks & MPC_SnowTracks are sampled
mel = unreal.MaterialEditingLibrary
for mp in ['/Game/SektorC/Map/Strassen_v6/Materials/M_Strassen_v6_PBR', '/Game/SektorC/Materials/M_Landscape_SektorC']:
    m = unreal.load_asset(mp)
    print('=== MAT:', mp)
    # check if snow tracks texture/mpc is referenced
    deps = unreal.EditorAssetLibrary.find_package_referencers_for_asset(mp, False)
    print('  referencers:', len(deps))
