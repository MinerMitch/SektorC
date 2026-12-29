
import unreal

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary

m_leaf = EAL.load_asset("/Game/SektorC/Materials/Foliage/M_Foliage_Leaf_Realistic")
print("Leaf mat:", m_leaf.get_name())
print("  blend_mode:", m_leaf.get_editor_property("blend_mode"))
print("  two_sided:", m_leaf.get_editor_property("two_sided"))
print("  used_with_instanced_static_meshes:", m_leaf.get_editor_property("used_with_instanced_static_meshes"))
print("  used_with_nanite:", m_leaf.get_editor_property("used_with_nanite"))
print("  bc_node:", MEL.get_material_property_input_node(m_leaf, unreal.MaterialProperty.MP_BASE_COLOR))
print("  om_node:", MEL.get_material_property_input_node(m_leaf, unreal.MaterialProperty.MP_OPACITY_MASK))
print("  rg_node:", MEL.get_material_property_input_node(m_leaf, unreal.MaterialProperty.MP_ROUGHNESS))
print("  stats:", MEL.get_statistics(m_leaf))

t = EAL.load_asset("/Game/SektorC/Materials/Textures/Foliage_UltraHD/T_Twig_Conifer_D")
print("T_Twig_Conifer_D:", t.get_name(), "has_alpha:", t.get_editor_property("compression_no_alpha"), "comp:", t.get_editor_property("compression_settings"))

mi_w = EAL.load_asset("/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Winter")
print("MI_Leaf_Nadel_Winter parent:", mi_w.get_editor_property("parent"))
for tp in mi_w.get_editor_property("texture_parameter_values"):
    print("  tex:", tp.parameter_info.name, "->", tp.parameter_value.get_name() if tp.parameter_value else None)
for sp in mi_w.get_editor_property("scalar_parameter_values"):
    print("  scalar:", sp.parameter_info.name, "=", sp.parameter_value)

