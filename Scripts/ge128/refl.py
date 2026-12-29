import unreal
a = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
for prop in ["b_refresh_extensions", "refresh_extensions"]:
    try:
        print(prop, a.get_editor_property(prop))
    except Exception as e:
        print(prop, "ERR", str(e)[:150])
print([n for n in dir(unreal) if "AnimGraphNode" in n][:80])
