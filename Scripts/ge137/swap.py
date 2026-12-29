import unreal, traceback, collections
OUT=[]
def P(*a):
    OUT.append(' '.join(str(x) for x in a))
    open(r'D:\SektorC\Scripts\ge137\swap.txt','w',encoding='utf-8').write('\n'.join(OUT))
def scaled(t, f):
    s = t.scale3d
    t.scale3d = unreal.Vector(s.x*f, s.y*f, s.z*f)
    return t
def hism(a):
    return a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)[0]
def clear_overrides(c):
    try:
        c.set_editor_property('override_materials', [])
    except Exception as e:
        P('ovr err', e)
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    B = '/Game/SektorC/FabFoliage_GE137/'
    spruce = [unreal.load_asset(B+'SM_GE137_NorwaySpruce_'+l) for l in 'ABC']
    haz_small = [unreal.load_asset(B+'SM_GE137_CommonHazel_Sapling_03'), unreal.load_asset(B+'SM_GE137_CommonHazel_Sapling_02')]
    haz_big = [unreal.load_asset(B+'SM_GE137_CommonHazel_Forest_03'), unreal.load_asset(B+'SM_GE137_CommonHazel_Forest_04')]
    assert all(spruce) and all(haz_small) and all(haz_big)
    stats = collections.Counter()
    actors = list(eas.get_all_level_actors())
    for a in actors:
        if 'GE137v' in a.get_actor_label():
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if not comps:
            continue
        c = comps[0]
        sm = c.get_editor_property('static_mesh')
        if not sm:
            continue
        nm = sm.get_name()
        if 'SM_GTA_Tree_Pine' in nm:
            kind = 'pine'
            variants = spruce
            f = 0.63
        elif 'SM_GE135_Strauch_Alder_Sapling_04' in nm:
            kind = 'shrub04'
            variants = haz_small
            f = 1.0
        elif 'SM_GE135_Strauch_Alder_Sapling_06' in nm:
            kind = 'shrub06'
            variants = haz_big
            f = 1.0
        else:
            continue
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            n = c.get_instance_count()
            ts = [c.get_instance_transform(i, False) for i in range(n)]
            k = len(variants)
            groups = [[scaled(t, f) for i, t in enumerate(ts) if i % k == v] for v in range(k)]
            targets = [a]
            for v in range(1, k):
                d = eas.duplicate_actor(a)
                d.set_actor_label(a.get_actor_label() + '_GE137v' + str(v))
                try:
                    d.set_folder_path(a.get_folder_path())
                except Exception:
                    pass
                targets.append(d)
            for v, tgt in enumerate(targets):
                tc = hism(tgt)
                tc.clear_instances()
                tc.set_static_mesh(variants[v])
                clear_overrides(tc)
                if groups[v]:
                    tc.add_instances(groups[v], False, False)
                if kind != 'pine':
                    tc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
                stats[kind + ':' + variants[v].get_name()] += tc.get_instance_count()
            P('HISM', a.get_actor_label(), kind, n, [len(g) for g in groups], [hism(t).get_instance_count() for t in targets])
        else:
            idx = stats['actor_' + kind]
            v = idx % len(variants)
            c.set_static_mesh(variants[v])
            clear_overrides(c)
            if kind != 'pine':
                c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            else:
                s = a.get_actor_scale3d()
                a.set_actor_scale3d(unreal.Vector(s.x*f, s.y*f, s.z*f))
            stats['actor_' + kind] += 1
            stats[kind + ':actor:' + variants[v].get_name()] += 1
    for kkey in sorted(stats):
        P('STAT', kkey, stats[kkey])
    # verify leftovers
    left = collections.Counter()
    newc = collections.Counter()
    for a in eas.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property('static_mesh')
            if not sm: continue
            nm = sm.get_name()
            cnt = c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 1
            if 'SM_GTA_Tree_Pine' in nm or 'Strauch_Alder_Sapling' in nm:
                left[nm] += cnt
            if 'GE137' in nm:
                newc[nm] += cnt
                ov = list(c.get_editor_property('override_materials'))
                if ov:
                    P('LEFTOVER OVR', a.get_actor_label(), len(ov))
    P('LEFT', dict(left))
    P('NEW', dict(newc))
    P('DONE')
except Exception:
    P(traceback.format_exc())
