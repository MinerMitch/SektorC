import unreal
MEL=unreal.MaterialEditingLibrary
src='/Game/SektorC/VFX/M_VFX_Schneefall_Winter'; dst='/Game/SektorC/VFX/M_VFX_Schneefall_Winter_PlayerFollow'
if not unreal.EditorAssetLibrary.does_asset_exist(dst):
    unreal.EditorAssetLibrary.duplicate_asset(src,dst)
m=unreal.load_asset(dst)
exprs=[]
seen=set()
def walk(e):
    if e is None or e.get_name() in seen: return
    seen.add(e.get_name()); exprs.append(e)
    for i in MEL.get_inputs_for_material_expression(m,e): walk(i)
walk(MEL.get_material_property_input_node(m,unreal.MaterialProperty.MP_OPACITY))
pan=[e for e in exprs if e.get_class().get_name()=='MaterialExpressionPanner']
tcs=[e for e in exprs if e.get_class().get_name()=='MaterialExpressionTextureCoordinate']
done=any(e.get_class().get_name()=='MaterialExpressionCustom' for e in exprs)
print('pan',len(pan),'tc',len(tcs),'done',done)
if not done:
    cu=MEL.create_material_expression(m,unreal.MaterialExpressionCustom,-900,0)
    cu.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT2)
    cu.set_editor_property('description','GE65 WorldAnchoredSnowUV')
    cu.set_editor_property('code','float r = max(length(WP.xy - Obj.xy), 100.0);\nfloat2 t = normalize(T.xy + float2(1e-4, 0));\nfloat ku = 4.0 / (6.2831853 * r);\nfloat kv = 4.0 / 5500.0;\nreturn UV + float2(-dot(Obj.xy, t) * ku, Obj.z * kv);')
    ins=[]
    for n in ['UV','Obj','T','WP']:
        ci=unreal.CustomInput(); ci.set_editor_property('input_name',n); ins.append(ci)
    cu.set_editor_property('inputs',ins)
    tc=MEL.create_material_expression(m,unreal.MaterialExpressionTextureCoordinate,-1200,0)
    ob=MEL.create_material_expression(m,unreal.MaterialExpressionObjectPositionWS,-1200,100)
    vt=MEL.create_material_expression(m,unreal.MaterialExpressionVertexTangentWS,-1200,200)
    wp=MEL.create_material_expression(m,unreal.MaterialExpressionWorldPosition,-1200,300)
    for e,n in [(tc,'UV'),(ob,'Obj'),(vt,'T'),(wp,'WP')]:
        print('c',n,MEL.connect_material_expressions(e,'',cu,n))
    for p in pan: print('p',MEL.connect_material_expressions(cu,'',p,'Coordinate'))
    MEL.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(dst,only_if_is_dirty=False)
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    l=a.get_actor_label()
    if not l.startswith('SC_Schneefall_Winter'): continue
    c=a.static_mesh_component
    if l=='SC_Schneefall_Winter_Salzstrasse37':
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_material(0,m)
        c.set_editor_property('bounds_scale',3.0)
        tags=list(a.tags)
        if 'SC_PlayerSnowfall' not in [str(x) for x in tags]: tags.append('SC_PlayerSnowfall'); a.tags=tags
        print('follow',l)
    else:
        a.set_actor_hidden_in_game(True); c.set_visibility(False)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        tags=list(a.tags)
        if 'SC_Snowfall_Standby' not in [str(x) for x in tags]: tags.append('SC_Snowfall_Standby'); a.tags=tags
        print('standby',l)
unreal.SystemLibrary.execute_console_command(None,'LiveCoding.Compile')
print('LC triggered')
