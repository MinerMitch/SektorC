
import unreal
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
print([m for m in dir(sms) if not m.startswith("_")])
print([m for m in dir(unreal.GeometryScript_AssetUtils) if "static_mesh" in m or "copy" in m])
print([m for m in dir(unreal.GeometryScript_Collision) if not m.startswith("_")])
