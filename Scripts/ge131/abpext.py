import unreal
p="/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed"
bad=0
for o in unreal.ObjectIterator(unreal.Object):
    try:
        pn = unreal.SystemLibrary.get_path_name(o)
    except Exception as e:
        bad+=1; continue
    if pn.startswith(p + ".") and "Ubergraph" not in pn and ":AnimGraph." not in pn:
        print(o.get_class().get_name(), pn)
print("bad", bad)
print([n for n in dir(unreal) if 'Extension' in n and 'Anim' in n])
