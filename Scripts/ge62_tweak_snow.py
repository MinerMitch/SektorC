
import unreal
EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary

for p, amt, th, cont in [
    ("/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Winter", 0.76, -0.05, 2.8),
    ("/Game/SektorC/Materials/Foliage/MI_Leaf_Nadel_Kiefer_Winter", 0.74, -0.04, 2.8),
]:
    mi = EAL.load_asset(p)
    MEL.set_material_instance_scalar_parameter_value(mi, "SnowAmount", amt)
    MEL.set_material_instance_scalar_parameter_value(mi, "SnowThreshold", th)
    MEL.set_material_instance_scalar_parameter_value(mi, "SnowContrast", cont)
    MEL.update_material_instance(mi)
    EAL.save_asset(p)
    print("Updated conifer snow:", mi.get_name())

