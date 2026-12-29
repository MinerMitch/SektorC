import unreal
a = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
gc = a.generated_class()
cdo = unreal.get_default_object(gc)
names = [n for n in dir(cdo)]
print("mixer attr", [n for n in names if "mixer" in n.lower() or "subsystem" in n.lower() or "extension" in n.lower()])
try:
    exts = a.get_editor_property("extensions")
    print("extensions", [e.get_class().get_name() for e in exts])
except Exception as e:
    print("ext err", e)
