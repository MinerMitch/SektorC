
import unreal
for n in dir(unreal.GeometryScript_MeshEdits):
    if "append" in n or "buffers" in n: print(n)
print(unreal.GeometryScriptSimpleMeshBuffers.__doc__)
for n in dir(unreal.GeometryScript_Materials):
    if not n.startswith("_") and "material" in n: print("mat", n)
print(unreal.GeometryScriptCopyMeshToAssetOptions.__doc__)
