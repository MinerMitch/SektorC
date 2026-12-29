
import unreal
for cls, keys in [(unreal.GeometryScript_MeshEdits, ["delete_triangle"]), (unreal.GeometryScript_NewAssetUtils, ["static_mesh"]), (unreal.GeometryScript_AssetUtils, ["copy_mesh_to"]), (unreal.GeometryScript_MeshDecomposition, ["split"])]:
    print(cls.__name__, [m for m in dir(cls) if any(k in m for k in keys)])
print([m for m in dir(unreal.EditorStaticMeshLibrary) if 'lod' in m.lower() or 'colli' in m.lower()][:30])
