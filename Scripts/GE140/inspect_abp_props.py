
import unreal, re

eas = unreal.EditorAssetLibrary
abp = eas.load_asset("/Game/SektorC/PlayerCharacter_GE140/Anims/M002_ABP_Unarmed")
cdo = unreal.get_default_object(abp.generated_class())
print("=== M002_ABP_Unarmed_C properties ===")
for name in dir(cdo):
    if name.startswith("_"): continue
    if any(k in name.lower() for k in ["ik", "rig", "foot", "enable", "trace", "ground", "speed", "move", "fall", "vel", "dir", "crouch", "control", "alpha", "weight"]):
        try:
            v = getattr(cdo, name)
            if not callable(v):
                print(f"  {name} = {v}")
        except Exception:
            pass

# Also check raw strings in M002_ABP_Unarmed.uasset for ControlRig / FootIK / CR_
raw = open(r"D:\SektorC\UnrealProject\SektorC\Content\SektorC\PlayerCharacter_GE140\Anims\M002_ABP_Unarmed.uasset", "rb").read()
hits = sorted(set(m.decode("ascii", "ignore") for m in re.findall(rb"[A-Za-z0-9_/]*(?:CR_|ControlRig|FootIK|IKTrace|ik_foot|EnableControl)[A-Za-z0-9_]*", raw)))
print("=== Raw ControlRig / FootIK strings in M002_ABP_Unarmed.uasset ===")
for h in hits:
    print(" ", h)
