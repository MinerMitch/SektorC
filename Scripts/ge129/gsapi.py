
import unreal
gs = unreal.GeometryScript_AssetUtils
print([m for m in dir(gs) if 'copy' in m])
print([m for m in dir(unreal.GeometryScript_MeshQueries) if 'vert' in m or 'tri' in m])
print([m for m in dir(unreal) if 'DynamicMesh' in m][:20])
