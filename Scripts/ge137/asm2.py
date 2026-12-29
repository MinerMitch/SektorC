import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    for n in ["NaniteAssemblyData", "NaniteAssemblyPart", "NaniteAssemblyNodeTransformSpace", "NaniteAssemblyBoneInfluence"]:
        t = getattr(unreal, n)
        P("==", n)
        try:
            obj = t()
            P(obj)
            P([x for x in dir(obj) if not x.startswith("_")])
        except Exception as e:
            P("ctor", e)
    sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A")
    # export task
    task = unreal.AssetExportTask()
    task.object = sk
    task.filename = r"D:\SektorC\Scripts\ge137\spruceA_export.fbx"
    task.automated = True
    task.replace_identical = True
    task.prompt = False
    ok = unreal.Exporter.run_asset_export_task(task)
    P("fbx export", ok)
    task2 = unreal.AssetExportTask()
    task2.object = sk
    task2.filename = r"D:\SektorC\Scripts\ge137\spruceA_export.copy"
    task2.automated = True
    task2.replace_identical = True
    task2.prompt = False
    try:
        ok2 = unreal.Exporter.run_asset_export_task(task2)
        P("copy export", ok2)
    except Exception as e:
        P("copy export err", e)
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\asm2.txt","w",encoding="utf-8").write("\n".join(OUT))
