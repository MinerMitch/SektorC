import shutil, os

cpp_path = r"D:\SektorC\UnrealProject\SektorC\Source\SektorC\Private\SektorCDayNightManager.cpp"
bak_path = cpp_path + ".bak_ge70"

if not os.path.exists(bak_path):
    shutil.copy2(cpp_path, bak_path)
    print("BACKUP CREATED:", bak_path)
else:
    print("BACKUP ALREADY EXISTS:", bak_path)

with open(cpp_path, "r", encoding="utf-8") as f:
    src = f.read()

# 1. Include HAL/IConsoleManager.h if missing
if "HAL/IConsoleManager.h" not in src:
    anchor = '#include "Materials/MaterialParameterCollection.h"'
    assert anchor in src, "Anchor include not found!"
    src = src.replace(anchor, anchor + '\n#include "HAL/IConsoleManager.h"', 1)

# 2. Insert traffic light controller namespace before constructor (idempotent check)
MARKER = "// === GE-70: Deutsche StVO-Ampelschaltung ==="
traffic_block = """// === GE-70: Deutsche StVO-Ampelschaltung ===
namespace
{
\tstatic TAutoConsoleVariable<int32> CVarTrafficLights(
\t\tTEXT("sc.TrafficLights"),
\t\t1,
\t\tTEXT("Deutsche StVO-Ampelschaltung (1=Aktiv, 0=Aus, 2=Nacht-Gelbblinken)."),
\t\tECVF_Default);

\tstatic TAutoConsoleVariable<float> CVarTrafficLightSpeed(
\t\tTEXT("sc.TrafficLightSpeed"),
\t\t1.0f,
\t\tTEXT("Geschwindigkeitsfaktor fuer die Ampelschaltung (1.0=Echtzeit, z.B. 5.0=Zeitraffer)."),
\t\tECVF_Default);

\tstatic TWeakObjectPtr<UMaterialParameterCollection> GTrafficLightsMPC;
\tstatic float GTrafficCycleTime = 0.0f;
\tstatic bool GTrafficMPCLoadAttempted = false;

\tstatic void UpdateTrafficLightsMPC(UWorld* World, float DeltaTime, float NightFactor)
\t{
\t\tif (!World)
\t\t{
\t\t\treturn;
\t\t}

\t\tif (!GTrafficLightsMPC.IsValid() && !GTrafficMPCLoadAttempted)
\t\t{
\t\t\tGTrafficMPCLoadAttempted = true;
\t\t\tGTrafficLightsMPC = LoadObject<UMaterialParameterCollection>(
\t\t\t\tnullptr,
\t\t\t\tTEXT("/Game/SektorC/Materials/Ampeln_Live/MPC_TrafficLights.MPC_TrafficLights"));
\t\t}

\t\tUMaterialParameterCollection* MPC = GTrafficLightsMPC.Get();
\t\tif (!MPC)
\t\t{
\t\t\treturn;
\t\t}

\t\tconst int32 Mode = CVarTrafficLights.GetValueOnGameThread();
\t\tconst float Speed = FMath::Max(0.0f, CVarTrafficLightSpeed.GetValueOnGameThread());
\t\tconstexpr float CycleDuration = 49.0f;

\t\tif (DeltaTime > 0.0f && Speed > 0.0f)
\t\t{
\t\t\tGTrafficCycleTime = FMath::Fmod(GTrafficCycleTime + DeltaTime * Speed, CycleDuration);
\t\t\tif (GTrafficCycleTime < 0.0f)
\t\t\t{
\t\t\t\tGTrafficCycleTime += CycleDuration;
\t\t\t}
\t\t}

\t\tfloat A_Red = 0.0f, A_Yellow = 0.0f, A_Green = 0.0f;
\t\tfloat B_Red = 0.0f, B_Yellow = 0.0f, B_Green = 0.0f;
\t\tfloat PedA_Red = 0.0f, PedA_Green = 0.0f;
\t\tfloat PedB_Red = 0.0f, PedB_Green = 0.0f;
\t\tfloat EmissiveBoost = FMath::Lerp(14.0f, 24.0f, FMath::Clamp(NightFactor, 0.0f, 1.0f));

\t\tif (Mode <= 0)
\t\t{
\t\t\tEmissiveBoost = 0.0f;
\t\t}
\t\telse if (Mode == 2)
\t\t{
\t\t\t// Nacht-Gelbblinken (1 Hz) auf Nebenachse B
\t\t\tconst bool bBlinkOn = (FMath::Fmod(GTrafficCycleTime, 1.0f) < 0.5f);
\t\t\tB_Yellow = bBlinkOn ? 1.0f : 0.0f;
\t\t}
\t\telse
\t\t{
\t\t\t// Exakter deutscher StVO-49s-Zyklus (Rot -> Rot-Gelb -> Gruen -> Gelb -> Rot)
\t\t\t// inkl. Alles-Rot-Raeumzeiten und vorgezogenem Fussgaenger-Rot (4s Raeumzeit)
\t\t\tconst float T = GTrafficCycleTime;
\t\t\tif (T < 18.0f)
\t\t\t{
\t\t\t\t// Achse A Gruen, Achse B Rot
\t\t\t\tA_Green = 1.0f;
\t\t\t\tB_Red = 1.0f;
\t\t\t\tPedA_Green = (T < 14.0f) ? 1.0f : 0.0f;
\t\t\t\tPedA_Red = (T < 14.0f) ? 0.0f : 1.0f;
\t\t\t\tPedB_Red = 1.0f;
\t\t\t}
\t\t\telse if (T < 21.0f)
\t\t\t{
\t\t\t\t// Achse A Gelb, Achse B Rot
\t\t\t\tA_Yellow = 1.0f;
\t\t\t\tB_Red = 1.0f;
\t\t\t\tPedA_Red = 1.0f;
\t\t\t\tPedB_Red = 1.0f;
\t\t\t}
\t\t\telse if (T < 23.0f)
\t\t\t{
\t\t\t\t// Alles-Rot-Raeumzeit
\t\t\t\tA_Red = 1.0f;
\t\t\t\tB_Red = 1.0f;
\t\t\t\tPedA_Red = 1.0f;
\t\t\t\tPedB_Red = 1.0f;
\t\t\t}
\t\t\telse if (T < 24.5f)
\t\t\t{
\t\t\t\t// Achse B Rot-Gelb (StVO)
\t\t\t\tA_Red = 1.0f;
\t\t\t\tB_Red = 1.0f;
\t\t\t\tB_Yellow = 1.0f;
\t\t\t\tPedA_Red = 1.0f;
\t\t\t\tPedB_Red = 1.0f;
\t\t\t}
\t\t\telse if (T < 42.5f)
\t\t\t{
\t\t\t\t// Achse B Gruen, Achse A Rot
\t\t\t\tA_Red = 1.0f;
\t\t\t\tB_Green = 1.0f;
\t\t\t\tPedA_Red = 1.0f;
\t\t\t\tPedB_Green = (T < 38.5f) ? 1.0f : 0.0f;
\t\t\t\tPedB_Red = (T < 38.5f) ? 0.0f : 1.0f;
\t\t\t}
\t\t\telse if (T < 45.5f)
\t\t\t{
\t\t\t\t// Achse B Gelb, Achse A Rot
\t\t\t\tA_Red = 1.0f;
\t\t\t\tB_Yellow = 1.0f;
\t\t\t\tPedA_Red = 1.0f;
\t\t\t\tPedB_Red = 1.0f;
\t\t\t}
\t\t\telse if (T < 47.5f)
\t\t\t{
\t\t\t\t// Alles-Rot-Raeumzeit
\t\t\t\tA_Red = 1.0f;
\t\t\t\tB_Red = 1.0f;
\t\t\t\tPedA_Red = 1.0f;
\t\t\t\tPedB_Red = 1.0f;
\t\t\t}
\t\t\telse
\t\t\t{
\t\t\t\t// Achse A Rot-Gelb (StVO)
\t\t\t\tA_Red = 1.0f;
\t\t\t\tA_Yellow = 1.0f;
\t\t\t\tB_Red = 1.0f;
\t\t\t\tPedA_Red = 1.0f;
\t\t\t\tPedB_Red = 1.0f;
\t\t\t}
\t\t}

\t\tUKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("A_Red"), A_Red);
\t\tUKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("A_Yellow"), A_Yellow);
\t\tUKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("A_Green"), A_Green);
\t\tUKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("B_Red"), B_Red);
\t\tUKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("B_Yellow"), B_Yellow);
\t\tUKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("B_Green"), B_Green);
\t\tUKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("PedA_Red"), PedA_Red);
\t\tUKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("PedA_Green"), PedA_Green);
\t\tUKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("PedB_Red"), PedB_Red);
\t\tUKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("PedB_Green"), PedB_Green);
\t\tUKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("EmissiveBoost"), EmissiveBoost);
\t}
}
// === END GE-70 ===

"""

if MARKER not in src:
    ctor_anchor = "ASektorCDayNightManager::ASektorCDayNightManager()"
    assert ctor_anchor in src, "Constructor anchor not found!"
    src = src.replace(ctor_anchor, traffic_block + ctor_anchor, 1)

# 3. Call UpdateTrafficLightsMPC from Tick()
tick_call = "UpdateTrafficLightsMPC(GetWorld(), DeltaTime, CurrentNightFactor);"
if tick_call not in src:
    tick_anchor = "\tUpdateMPCParameters();\n\n\t// Update dynamic lamp pool"
    if tick_anchor not in src:
        tick_anchor = "\tUpdateMPCParameters();\r\n\r\n\t// Update dynamic lamp pool"
    assert tick_anchor in src, "Tick anchor not found!"
    sep = "\r\n" if "\r\n" in tick_anchor else "\n"
    src = src.replace(
        tick_anchor,
        f"\tUpdateMPCParameters();{sep}\t{tick_call}{sep}{sep}\t// Update dynamic lamp pool",
        1,
    )

with open(cpp_path, "w", encoding="utf-8") as f:
    f.write(src)

print("PATCHED SUCCESSFULLY:", cpp_path)

