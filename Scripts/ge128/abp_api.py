import unreal
a = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
print([m for m in dir(unreal.BlueprintEditorLibrary) if not m.startswith("_")])
print([m for m in dir(a) if "compil" in m.lower() or "exten" in m.lower() or "refresh" in m.lower()])
