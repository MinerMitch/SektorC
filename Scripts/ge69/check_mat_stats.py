
import unreal, time

t0 = time.time()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

DEST_MAT = "/Game/SektorC/Materials/Winter_v2"
DEST_TEX = "/Game/SektorC/Textures/Winter_v2"

# 1) Fix M_Fahrbahn_Winter_Mafia2: fix variable name typos EdgeSnowAmt -> EdgeSnowAmount, CenterSlushAmt -> CenterSlushAmount
m_road = unreal.load_asset(f"{DEST_MAT}/M_Fahrbahn_Winter_Mafia2")
# Inspect expressions & fix custom code directly
for expr in mel.get_material_expressions(m_road) if hasattr(mel, "get_material_expressions") else []:
    pass

# Cleanly rebuild M_Fahrbahn_Winter_Mafia2 custom code by updating the two Custom nodes or rebuilding cleanly
# Let's inspect all 4 materials' compile status first via MaterialEditingLibrary.get_statistics
for mname in ["M_Fenster_InteriorParallax", "M_Schneewall_Bordstein", "M_Fahrbahn_Winter_Mafia2", "M_Gebaeude_Winter_WetBase"]:
    m = unreal.load_asset(f"{DEST_MAT}/{mname}")
    st = mel.get_statistics(m)
    print(f"BEFORE {mname}: num_vs={st.num_vertex_shader_instructions}, num_ps={st.num_pixel_shader_instructions}, samplers={st.num_samplers}")

