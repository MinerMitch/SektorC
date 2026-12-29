
import unreal

sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ed_w = sub.get_editor_world()

for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SC_NPC_04_Spitzel_Salzstrasse_Ost':
        for sx, sy in [(-15820, -6950), (-15750, -7150), (-16100, -6700)]:
            hit = unreal.SystemLibrary.line_trace_single(
                ed_w, unreal.Vector(sx, sy, 4800.0), unreal.Vector(sx, sy, -500.0),
                unreal.TraceTypeQuery.ECC_VISIBILITY, False, [], unreal.DrawDebugTrace.NONE, True
            )
            if hit:
                res = hit.to_tuple()
                imp = res[5]
                aname = res[9].get_actor_label() if res[9] else ''
                if 'Auto' not in aname and 'Daecher' not in aname and imp.z < 2450.0:
                    a.set_actor_location(unreal.Vector(sx, sy, imp.z), False, False)
                    print(f'MOVED SC_NPC_04 -> ({sx}, {sy}, {imp.z:.1f}) [{aname}]')
                    break

saved = unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
dirty_content = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print('SAVED:', saved, 'REMAINING_DIRTY_MAPS:', len(dirty_maps), 'REMAINING_DIRTY_CONTENT:', len(dirty_content))
