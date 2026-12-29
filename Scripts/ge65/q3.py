import unreal
m=unreal.load_asset('/Game/SektorC/VFX/M_VFX_Schneefall_Winter')
for p in [unreal.MaterialProperty.MP_EMISSIVE_COLOR,unreal.MaterialProperty.MP_OPACITY,unreal.MaterialProperty.MP_BASE_COLOR,unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET]:
    print(p, unreal.MaterialEditingLibrary.get_material_property_input_node(m,p))
seen=set()
def walk(e,d=0):
    if e is None or e.get_name() in seen: return
    seen.add(e.get_name()); n=e.get_class().get_name(); extra=''
    if n=='MaterialExpressionCustom': extra=e.get_editor_property('code')[:1200]
    if n=='MaterialExpressionTextureSample' or n=='MaterialExpressionTextureObject':
        try: extra=str(e.get_editor_property('texture').get_path_name())
        except: pass
    print('  '*d+n,extra)
    for i in unreal.MaterialEditingLibrary.get_inputs_for_material_expression(m,e): walk(i,d+1)
for p in [unreal.MaterialProperty.MP_EMISSIVE_COLOR,unreal.MaterialProperty.MP_OPACITY]:
    walk(unreal.MaterialEditingLibrary.get_material_property_input_node(m,p))
