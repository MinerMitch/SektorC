import unreal, traceback
OUT=[]
def P(*a):
    OUT.append(' '.join(str(x) for x in a))
    open(r'D:\SektorC\Scripts\ge137\hazel_cmd.txt','w',encoding='utf-8').write('\n'.join(OUT))
EMPTY = '(SphereElems=,BoxElems=,SphylElems=,ConvexElems=,TaperedCapsuleElems=,LevelSetElems=,SkinnedLevelSetElems=,MLLevelSetElems=,SkinnedTriangleMeshElems=)'
def clear_collision(sm):
    bs = sm.get_editor_property('body_setup')
    agg = bs.get_editor_property('agg_geom')
    agg.import_text(EMPTY)
    bs.set_editor_property('agg_geom', agg)
    try:
        bs.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
    except Exception as e:
        P('trace err', e)
    agg2 = sm.get_editor_property('body_setup').get_editor_property('agg_geom')
    return [len(list(agg2.get_editor_property(k))) for k in ['sphyl_elems','convex_elems','box_elems','sphere_elems']]
try:
    base = '/Game/SektorC/FabFoliage_GE137/'
    mi_two = unreal.load_asset(base + 'MI_GE137_Hazel_TwoSided')
    mi_tile = unreal.load_asset(base + 'MI_GE137_Hazel_Tileable')
    for n in ['Forest_04', 'Sapling_03', 'Sapling_02']:
        src = '/Game/CommonHazel/Geometry/SimpleWind/SM_CommonHazel_' + n
        dst = base + 'SM_GE137_CommonHazel_' + n
        if not unreal.EditorAssetLibrary.does_asset_exist(dst):
            ok = unreal.EditorAssetLibrary.duplicate_asset(src, dst)
            P('dup', n, bool(ok))
        sm = unreal.load_asset(dst)
        for i, m in enumerate(sm.static_materials):
            mi = m.material_interface
            nm = mi.get_name() if mi else ''
            if 'TwoSided' in nm:
                sm.set_material(i, mi_two)
            elif 'Tileable' in nm:
                sm.set_material(i, mi_tile)
        P('coll after', n, clear_collision(sm))
        b = sm.get_bounding_box()
        P('hazel', n, 'h', round(b.max.z-b.min.z), 'xy', round(b.max.x-b.min.x), round(b.max.y-b.min.y), [(str(m.material_slot_name), m.material_interface.get_name() if m.material_interface else None) for m in sm.static_materials])
        P('saved', n, unreal.EditorAssetLibrary.save_loaded_asset(sm, False))
        sm = None
        unreal.SystemLibrary.collect_garbage()
    mel = unreal.MaterialEditingLibrary
    for n in ['MI_GE137_Spruce_Bark','MI_GE137_Spruce_Foliage','MI_GE137_Spruce_Decorations']:
        mi = unreal.load_asset(base + n)
        names = [str(x) for x in mel.get_scalar_parameter_names(mi)]
        P('SCALAR', n, len(names), [x for x in names if 'ind' in x.lower() or 'wpo' in x.lower()])
        bm = mi.get_base_material()
        P('  base', bm.get_path_name())
    P('DONE')
except Exception:
    P(traceback.format_exc())
