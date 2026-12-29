
import unreal
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

for mp in ("/Game/SektorC/Materials/Sommer_v1/M_Landscape_Sommer_v1", "/Game/SektorC/Materials/Sommer_v1/M_Gras_Sommer_3D"):
    m = eal.load_asset(mp)
    print(mp, "stats:", mel.get_statistics(m))

for s in ("Winter", "Fruehling", "Sommer"):
    sm = eal.load_asset(f"/Game/SektorC/Foliage/{s}/SM_Baum_Laub_Gross_{s}")
    if sm:
        b = sm.get_bounds()
        print(f"Tree {s}: extent=({b.box_extent.x:.1f},{b.box_extent.y:.1f},{b.box_extent.z:.1f}), mats={sm.get_num_sections(0)}")
    else:
        print(f"Tree {s}: MISSING")

# Check if SM_Gras_Bueschel_Kurz has vertex colors
smg = eal.load_asset("/Game/SektorC/Foliage/Gras_Sommer/SM_Gras_Bueschel_Kurz")
if smg:
    print("Gras_Kurz bounds:", smg.get_bounds().box_extent)
