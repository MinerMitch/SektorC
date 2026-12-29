import unreal
LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
UES=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
if LES.is_in_play_in_editor():
    LES.editor_request_end_play(); print("PIE_STOPPED")
AT=unreal.AssetToolsHelpers.get_asset_tools(); MEL=unreal.MaterialEditingLibrary
p='/Game/SektorC/Materials/M_SektorC_Moon'
if unreal.EditorAssetLibrary.does_asset_exist(p):
    mat=unreal.load_asset(p)
else:
    mat=AT.create_asset('M_SektorC_Moon','/Game/SektorC/Materials',unreal.Material,unreal.MaterialFactoryNew())
    mat.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property('blend_mode',unreal.BlendMode.BLEND_ADDITIVE)
    for k in ['apply_fogging','b_apply_fogging']:
        try: mat.set_editor_property(k,False); print("fog off",k); break
        except Exception as e: pass
    col=MEL.create_material_expression(mat,unreal.MaterialExpressionConstant3Vector,-800,0); col.set_editor_property('constant',unreal.LinearColor(0.92,0.94,1.0,1))
    br=MEL.create_material_expression(mat,unreal.MaterialExpressionScalarParameter,-800,200); br.set_editor_property('parameter_name','Brightness'); br.set_editor_property('default_value',1.0)
    ns=MEL.create_material_expression(mat,unreal.MaterialExpressionNoise,-800,350); ns.set_editor_property('scale',0.00012)
    ml=MEL.create_material_expression(mat,unreal.MaterialExpressionLinearInterpolate,-500,300)
    a=MEL.create_material_expression(mat,unreal.MaterialExpressionConstant,-700,450); a.set_editor_property('r',0.62)
    b=MEL.create_material_expression(mat,unreal.MaterialExpressionConstant,-700,520); b.set_editor_property('r',1.0)
    MEL.connect_material_expressions(a,'',ml,'A'); MEL.connect_material_expressions(b,'',ml,'B'); MEL.connect_material_expressions(ns,'',ml,'Alpha')
    fr=MEL.create_material_expression(mat,unreal.MaterialExpressionFresnel,-500,500)
    om=MEL.create_material_expression(mat,unreal.MaterialExpressionOneMinus,-350,500); MEL.connect_material_expressions(fr,'',om,'')
    k=MEL.create_material_expression(mat,unreal.MaterialExpressionConstant,-500,650); k.set_editor_property('r',8.0)
    m1=MEL.create_material_expression(mat,unreal.MaterialExpressionMultiply,-300,0); MEL.connect_material_expressions(col,'',m1,'A'); MEL.connect_material_expressions(ml,'',m1,'B')
    m2=MEL.create_material_expression(mat,unreal.MaterialExpressionMultiply,-200,100); MEL.connect_material_expressions(m1,'',m2,'A'); MEL.connect_material_expressions(br,'',m2,'B')
    m3=MEL.create_material_expression(mat,unreal.MaterialExpressionMultiply,-100,200); MEL.connect_material_expressions(m2,'',m3,'A'); MEL.connect_material_expressions(om,'',m3,'B')
    m4=MEL.create_material_expression(mat,unreal.MaterialExpressionMultiply,0,200); MEL.connect_material_expressions(m3,'',m4,'A'); MEL.connect_material_expressions(k,'',m4,'B')
    MEL.connect_material_property(m4,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(mat); unreal.EditorAssetLibrary.save_asset(p)
    print("MAT_CREATED")
EAS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ex=[x for x in EAS.get_all_level_actors() if 'SC_MoonDisc' in [str(t) for t in x.tags] or 'mond' in x.get_actor_label().lower() or 'moon' in x.get_actor_label().lower()]
print("EXISTING",[x.get_actor_label()+':'+x.get_class().get_name() for x in ex])
if not [x for x in ex if 'SC_MoonDisc' in [str(t) for t in x.tags]]:
    act=EAS.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,450000))
    act.set_actor_label('SC_Mond_Scheibe'); act.tags=['SC_MoonDisc']
    smc=act.static_mesh_component
    smc.set_mobility(unreal.ComponentMobility.MOVABLE)
    smc.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Sphere'))
    smc.set_material(0,mat); smc.set_cast_shadow(False); smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    smc.set_editor_property('affect_distance_field_lighting',False)
    act.set_actor_scale3d(unreal.Vector(95,95,95))
    print("MOON_SPAWNED")
unreal.SystemLibrary.execute_console_command(None,"LiveCoding.Compile")

