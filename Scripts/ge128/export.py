import unreal
a = unreal.load_asset("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed")
gc = a.generated_class()
print("gc", gc)
props = []
try:
    for f in unreal.ObjectIterator(unreal.Struct):
        pass
except Exception as e:
    print(e)
# list properties of generated class via reflection of class default object using get_editor_property names is not available; use export text
t = unreal.SystemLibrary.get_object_name(gc)
print(t)
unreal.SystemLibrary.execute_console_command(None, "OBJ EXPORT TYPE=AnimBlueprintGeneratedClass NAME=ABP_Unarmed_C FILE=D:/SektorC/Scripts/ge128/abp_export.txt")
