
import unreal, os

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()

# 1. Raw-byte check on BP_ThirdPersonCharacter.uasset
bp_file = r"D:\SektorC\UnrealProject\SektorC\Content\ThirdPerson\Blueprints\BP_ThirdPersonCharacter.uasset"
raw = open(bp_file, "rb").read()
needles = [
    b"Hair_S_CurlyFade",
    b"Beard_S_Full",
    b"Mustache_L_Messy",
    b"GB_m_002_nrw_FaceMesh_Hair_S_CurlyFade",
    b"GB_m_002_nrw_FaceMesh_Beard_S_Full",
    b"GB_m_002_nrw_FaceMesh_Mustache_L_Messy",
]
print("=== RAW BYTE CHECK ===")
all_ok = True
for n in needles:
    found = n in raw
    print(f"  {n.decode()}: {found}")
    if not found:
        all_ok = False
print("RAW_BYTE_ALL_OK:", all_ok)

# 2. Check dirty packages & save if any content dirty
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
dirty_content = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
if len(dirty_content) > 0:
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False, True)
    dirty_content = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()

print(f"IN_PIE={les.is_in_play_in_editor()}")
print(f"DIRTY_MAPS={len(dirty_maps)}")
print(f"DIRTY_CONTENT={len(dirty_content)}")
