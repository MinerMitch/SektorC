#include "SektorCDayNightManager.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/MeshComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SceneComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "WheeledVehiclePawn.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialParameterCollection.h"
#include "HAL/IConsoleManager.h"
#include "Misc/DateTime.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/Pawn.h"


// === GE-70: Deutsche StVO-Ampelschaltung ===
namespace
{
	static TAutoConsoleVariable<int32> CVarTrafficLights(
		TEXT("sc.TrafficLights"),
		1,
		TEXT("Deutsche StVO-Ampelschaltung (1=Aktiv, 0=Aus, 2=Nacht-Gelbblinken)."),
		ECVF_Default);

	static TAutoConsoleVariable<float> CVarTrafficLightSpeed(
		TEXT("sc.TrafficLightSpeed"),
		1.0f,
		TEXT("Geschwindigkeitsfaktor fuer die Ampelschaltung (1.0=Echtzeit, z.B. 5.0=Zeitraffer)."),
		ECVF_Default);

	static TWeakObjectPtr<UMaterialParameterCollection> GTrafficLightsMPC;
	static float GTrafficCycleTime = 0.0f;
	static bool GTrafficMPCLoadAttempted = false;

	static void UpdateTrafficLightsMPC(UWorld* World, float DeltaTime, float NightFactor)
	{
		if (!World)
		{
			return;
		}

		if (!GTrafficLightsMPC.IsValid() && !GTrafficMPCLoadAttempted)
		{
			GTrafficMPCLoadAttempted = true;
			GTrafficLightsMPC = LoadObject<UMaterialParameterCollection>(
				nullptr,
				TEXT("/Game/SektorC/Materials/Ampeln_Live/MPC_TrafficLights.MPC_TrafficLights"));
		}

		UMaterialParameterCollection* MPC = GTrafficLightsMPC.Get();
		if (!MPC)
		{
			return;
		}

		const int32 Mode = CVarTrafficLights.GetValueOnGameThread();
		const float Speed = FMath::Max(0.0f, CVarTrafficLightSpeed.GetValueOnGameThread());
		constexpr float CycleDuration = 49.0f;

		if (DeltaTime > 0.0f && Speed > 0.0f)
		{
			GTrafficCycleTime = FMath::Fmod(GTrafficCycleTime + DeltaTime * Speed, CycleDuration);
			if (GTrafficCycleTime < 0.0f)
			{
				GTrafficCycleTime += CycleDuration;
			}
		}

		float A_Red = 0.0f, A_Yellow = 0.0f, A_Green = 0.0f;
		float B_Red = 0.0f, B_Yellow = 0.0f, B_Green = 0.0f;
		float PedA_Red = 0.0f, PedA_Green = 0.0f;
		float PedB_Red = 0.0f, PedB_Green = 0.0f;
		float EmissiveBoost = FMath::Lerp(7.5f, 12.0f, FMath::Clamp(NightFactor, 0.0f, 1.0f));

		if (Mode <= 0)
		{
			EmissiveBoost = 0.0f;
		}
		else if (Mode == 2)
		{
			// Nacht-Gelbblinken (1 Hz) auf Nebenachse B
			const bool bBlinkOn = (FMath::Fmod(GTrafficCycleTime, 1.0f) < 0.5f);
			B_Yellow = bBlinkOn ? 1.0f : 0.0f;
		}
		else
		{
			// Exakter deutscher StVO-49s-Zyklus (Rot -> Rot-Gelb -> Gruen -> Gelb -> Rot)
			// inkl. Alles-Rot-Raeumzeiten und vorgezogenem Fussgaenger-Rot (4s Raeumzeit)
			const float T = GTrafficCycleTime;
			if (T < 18.0f)
			{
				// Achse A Gruen, Achse B Rot
				A_Green = 1.0f;
				B_Red = 1.0f;
				PedA_Green = (T < 14.0f) ? 1.0f : 0.0f;
				PedA_Red = (T < 14.0f) ? 0.0f : 1.0f;
				PedB_Red = 1.0f;
			}
			else if (T < 21.0f)
			{
				// Achse A Gelb, Achse B Rot
				A_Yellow = 1.0f;
				B_Red = 1.0f;
				PedA_Red = 1.0f;
				PedB_Red = 1.0f;
			}
			else if (T < 23.0f)
			{
				// Alles-Rot-Raeumzeit
				A_Red = 1.0f;
				B_Red = 1.0f;
				PedA_Red = 1.0f;
				PedB_Red = 1.0f;
			}
			else if (T < 24.5f)
			{
				// Achse B Rot-Gelb (StVO)
				A_Red = 1.0f;
				B_Red = 1.0f;
				B_Yellow = 1.0f;
				PedA_Red = 1.0f;
				PedB_Red = 1.0f;
			}
			else if (T < 42.5f)
			{
				// Achse B Gruen, Achse A Rot
				A_Red = 1.0f;
				B_Green = 1.0f;
				PedA_Red = 1.0f;
				PedB_Green = (T < 38.5f) ? 1.0f : 0.0f;
				PedB_Red = (T < 38.5f) ? 0.0f : 1.0f;
			}
			else if (T < 45.5f)
			{
				// Achse B Gelb, Achse A Rot
				A_Red = 1.0f;
				B_Yellow = 1.0f;
				PedA_Red = 1.0f;
				PedB_Red = 1.0f;
			}
			else if (T < 47.5f)
			{
				// Alles-Rot-Raeumzeit
				A_Red = 1.0f;
				B_Red = 1.0f;
				PedA_Red = 1.0f;
				PedB_Red = 1.0f;
			}
			else
			{
				// Achse A Rot-Gelb (StVO)
				A_Red = 1.0f;
				A_Yellow = 1.0f;
				B_Red = 1.0f;
				PedA_Red = 1.0f;
				PedB_Red = 1.0f;
			}
		}

		UKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("A_Red"), A_Red);
		UKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("A_Yellow"), A_Yellow);
		UKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("A_Green"), A_Green);
		UKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("B_Red"), B_Red);
		UKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("B_Yellow"), B_Yellow);
		UKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("B_Green"), B_Green);
		UKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("PedA_Red"), PedA_Red);
		UKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("PedA_Green"), PedA_Green);
		UKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("PedB_Red"), PedB_Red);
		UKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("PedB_Green"), PedB_Green);
		UKismetMaterialLibrary::SetScalarParameterValue(World, MPC, TEXT("EmissiveBoost"), EmissiveBoost);
	}
}
// === END GE-70 ===

ASektorCDayNightManager::ASektorCDayNightManager()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = true;

	SceneRoot = CreateDefaultSubobject<USceneComponent>(TEXT("SceneRoot"));
	SetRootComponent(SceneRoot);

	// Dedicated non-atmosphere directional light for silvery winter moonlight
	MoonLightComponent = CreateDefaultSubobject<UDirectionalLightComponent>(TEXT("MoonLightComponent"));
	MoonLightComponent->SetupAttachment(SceneRoot);
	MoonLightComponent->SetMobility(EComponentMobility::Movable);
	MoonLightComponent->SetAtmosphereSunLight(false);
	MoonLightComponent->SetIntensity(0.0f);
	MoonLightComponent->SetLightColor(MoonLightColor);
	MoonLightComponent->SetCastShadows(true);
	MoonLightComponent->bUseTemperature = false;
	MoonLightComponent->SetVisibility(false);
}

void ASektorCDayNightManager::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);

	ResetCalendarToStart();

	DiscoverSceneActors();
	EnsureMPC();
	ApplyLightingForCurrentTime();
}

void ASektorCDayNightManager::BeginPlay()
{
	Super::BeginPlay();

	TimeOfDayHours = FMath::Fmod(FMath::Max(0.0f, StartTimeHours), 24.0f);
	ResetCalendarToStart();

	DiscoverSceneActors();
	EnsureMPC();
	LoadLampPositionsIfEmpty();
	InitializeLampLightPool();
	DiscoverAndAttachVehicleLights();
	ApplyLightingForCurrentTime();

	UE_LOG(LogTemp, Log, TEXT("[SektorCDayNightManager] Started at %.2fh | DayLength=%.1f min | Lamps=%d | Pool=%d"),
		TimeOfDayHours, DayLengthMinutes, StreetLampPositions.Num(), LampLightPool.Num());
}

void ASektorCDayNightManager::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	// GE65: Dynamischer Spieler-Schneefall - der Actor mit Tag "SC_PlayerSnowfall" folgt Kamera/Pawn (zu Fuss oder im Auto)
	if (UWorld* SnowWorld = GetWorld(); SnowWorld && SnowWorld->IsGameWorld())
	{
		static TWeakObjectPtr<AActor> SC_SnowActor;
		static TWeakObjectPtr<UWorld> SC_SnowWorld;
		if (SC_SnowWorld.Get() != SnowWorld || !SC_SnowActor.IsValid())
		{
			SC_SnowWorld = SnowWorld;
			SC_SnowActor.Reset();
			for (TActorIterator<AActor> It(SnowWorld); It; ++It)
			{
				if (It->ActorHasTag(TEXT("SC_PlayerSnowfall"))) { SC_SnowActor = *It; break; }
			}
		}
		APlayerController* SnowPC = SnowWorld->GetFirstPlayerController();
		AActor* SnowActor = SC_SnowActor.Get();
		if (SnowActor && SnowPC)
		{
			APawn* SnowPawn = SnowPC->GetPawn();
			const FVector Focus = SnowPC->PlayerCameraManager ? SnowPC->PlayerCameraManager->GetCameraLocation()
				: (SnowPawn ? SnowPawn->GetActorLocation() : SnowActor->GetActorLocation());
			FVector Vel = SnowPawn ? SnowPawn->GetVelocity() : FVector::ZeroVector;
			Vel.Z = 0.f;
			const FVector Lead = Vel.GetClampedToMaxSize(4000.f) * 0.35f; // bis 14 m Vorlauf bei schneller Autofahrt
			const FVector Target(Focus.X + Lead.X, Focus.Y + Lead.Y, Focus.Z - 300.f);
			const FVector Cur = SnowActor->GetActorLocation();
			const FVector NewLoc = FVector::Dist(Cur, Target) > 20000.f ? Target : FMath::VInterpTo(Cur, Target, DeltaTime, 5.f);
			SnowActor->SetActorLocation(NewLoc, false, nullptr, ETeleportType::TeleportPhysics);
		}
	}

	HandleDebugInput();

	if (!bPauseCycle && DayLengthMinutes > 0.01f && TimeScaleMultiplier > 0.0f)
	{
		const float HoursPerRealSecond = 24.0f / (DayLengthMinutes * 60.0f);
		TimeOfDayHours += DeltaTime * HoursPerRealSecond * TimeScaleMultiplier;
		// Midnight rollover: wrap time AND advance the calendar (month/year/leap-year aware)
		while (TimeOfDayHours >= 24.0f)
		{
			TimeOfDayHours -= 24.0f;
			AdvanceCalendarDays(1);
		}
		while (TimeOfDayHours < 0.0f)
		{
			TimeOfDayHours += 24.0f;
			AdvanceCalendarDays(-1);
		}
	}

	ComputeSunAngles(TimeOfDayHours, CurrentSunElevationDeg, CurrentSunAzimuthDeg);
	// Smooth ramp from 0.0 at +4 deg sun elevation to 1.0 at -2 deg sun elevation
	CurrentNightFactor = 1.0f - FMath::SmoothStep(-2.0f, 4.0f, CurrentSunElevationDeg);

	UpdateSunAndMoonLighting();
	UpdateAtmosphereAndFog();
	UpdateMPCParameters();
	UpdateTrafficLightsMPC(GetWorld(), DeltaTime, CurrentNightFactor);

	// Update dynamic lamp pool at ~15 Hz (smooth, negligible CPU cost)
	LampPoolUpdateAccum += DeltaTime;
	if (LampPoolUpdateAccum >= 0.065f)
	{
		LampPoolUpdateAccum = 0.0f;
		UpdateLampLightPool();
	}

	// Periodic fallback scan for any newly spawned vehicles
	VehicleScanAccum += DeltaTime;
	if (VehicleScanAccum >= 2.0f)
	{
		VehicleScanAccum = 0.0f;
		DiscoverAndAttachVehicleLights();
	}
	UpdateVehicleLights();
}

void ASektorCDayNightManager::SetTimeOfDay(float NewTimeHours)
{
	TimeOfDayHours = FMath::Fmod(NewTimeHours, 24.0f);
	if (TimeOfDayHours < 0.0f)
	{
		TimeOfDayHours += 24.0f;
	}
	ApplyLightingForCurrentTime();
}

void ASektorCDayNightManager::ApplyLightingForCurrentTime()
{
	DiscoverSceneActors();
	EnsureMPC();

	ComputeSunAngles(TimeOfDayHours, CurrentSunElevationDeg, CurrentSunAzimuthDeg);
	CurrentNightFactor = 1.0f - FMath::SmoothStep(-2.0f, 4.0f, CurrentSunElevationDeg);

	UpdateSunAndMoonLighting();
	UpdateAtmosphereAndFog();
	UpdateMPCParameters();

	if (LampLightPool.Num() > 0)
	{
		UpdateLampLightPool();
	}
	if (GetWorld() && GetWorld()->IsGameWorld())
	{
		UpdateVehicleLights();
	}
}

void ASektorCDayNightManager::ComputeSunAngles(float LocalTimeHours, float& OutElevationDeg, float& OutAzimuthDeg) const
{
	// Solar declination (degrees): -23.44 deg around winter solstice (DayOfYear ~ 355)
	const float DeclAngleDeg = (360.0f / 365.0f) * static_cast<float>(DayOfYear + 10);
	const float DeclinationDeg = -23.44f * FMath::Cos(FMath::DegreesToRadians(DeclAngleDeg));

	// Equation of time (minutes)
	const float BDeg = (360.0f / 365.0f) * static_cast<float>(DayOfYear - 81);
	const float BRad = FMath::DegreesToRadians(BDeg);
	const float EoTMinutes = 9.87f * FMath::Sin(2.0f * BRad) - 7.53f * FMath::Cos(BRad) - 1.5f * FMath::Sin(BRad);

	// True solar time (hours)
	const float StandardMeridianDeg = 15.0f * TimeZoneOffsetHours;
	const float TimeOffsetMinutes = 4.0f * (LongitudeDeg - StandardMeridianDeg) + EoTMinutes;
	const float SolarTimeHours = LocalTimeHours + (TimeOffsetMinutes / 60.0f);

	// Solar hour angle (degrees): negative before solar noon, positive after solar noon
	const float HourAngleDeg = 15.0f * (SolarTimeHours - 12.0f);

	const float LatRad = FMath::DegreesToRadians(LatitudeDeg);
	const float DecRad = FMath::DegreesToRadians(DeclinationDeg);
	const float HourRad = FMath::DegreesToRadians(HourAngleDeg);

	const float SinElev = FMath::Sin(LatRad) * FMath::Sin(DecRad)
		+ FMath::Cos(LatRad) * FMath::Cos(DecRad) * FMath::Cos(HourRad);
	const float ClampedSinElev = FMath::Clamp(SinElev, -1.0f, 1.0f);
	const float ElevRad = FMath::Asin(ClampedSinElev);
	OutElevationDeg = FMath::RadiansToDegrees(ElevRad);

	const float CosElev = FMath::Max(0.0001f, FMath::Cos(ElevRad));
	const float CosLat = FMath::Max(0.0001f, FMath::Cos(LatRad));
	const float CosAz = FMath::Clamp((FMath::Sin(DecRad) - ClampedSinElev * FMath::Sin(LatRad)) / (CosElev * CosLat), -1.0f, 1.0f);
	float AzDeg = FMath::RadiansToDegrees(FMath::Acos(CosAz));

	if (HourAngleDeg > 0.0f)
	{
		AzDeg = 360.0f - AzDeg;
	}
	OutAzimuthDeg = FMath::Fmod(AzDeg + 360.0f, 360.0f);
}

void ASektorCDayNightManager::DiscoverSceneActors()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	if (!IsValid(SunLight))
	{
		ADirectionalLight* FallbackDir = nullptr;
		for (TActorIterator<ADirectionalLight> It(World); It; ++It)
		{
			ADirectionalLight* Candidate = *It;
			if (!IsValid(Candidate))
			{
				continue;
			}
			if (!FallbackDir)
			{
				FallbackDir = Candidate;
			}
			if (UDirectionalLightComponent* DLC = Cast<UDirectionalLightComponent>(Candidate->GetLightComponent()))
			{
				if (DLC->bAtmosphereSunLight)
				{
					SunLight = Candidate;
					break;
				}
			}
		}
		if (!IsValid(SunLight))
		{
			SunLight = FallbackDir;
		}
	}

	if (!IsValid(SkyLight))
	{
		for (TActorIterator<ASkyLight> It(World); It; ++It)
		{
			if (IsValid(*It))
			{
				SkyLight = *It;
				break;
			}
		}
	}

	if (!IsValid(HeightFog))
	{
		for (TActorIterator<AExponentialHeightFog> It(World); It; ++It)
		{
			if (IsValid(*It))
			{
				HeightFog = *It;
				break;
			}
		}
	}
}

void ASektorCDayNightManager::EnsureMPC()
{
	if (!DayNightMPC)
	{
		DayNightMPC = LoadObject<UMaterialParameterCollection>(
			nullptr,
			TEXT("/Game/SektorC/Materials/MPC_DayNight.MPC_DayNight"));
	}
}

void ASektorCDayNightManager::LoadLampPositionsIfEmpty()
{
	if (StreetLampPositions.Num() > 0)
	{
		return;
	}

	// Fallback 1: load pre-extracted CSV from Content/SektorC/Data/StreetLampPositions.csv
	const FString FullCsvPath = FPaths::Combine(FPaths::ProjectContentDir(), LampPositionsCsvRelativePath);
	FString CsvText;
	if (FFileHelper::LoadFileToString(CsvText, *FullCsvPath))
	{
		TArray<FString> Lines;
		CsvText.ParseIntoArrayLines(Lines, true);
		for (const FString& Line : Lines)
		{
			if (Line.IsEmpty() || Line.StartsWith(TEXT("#")) || Line.StartsWith(TEXT("x")) || Line.StartsWith(TEXT("X")))
			{
				continue;
			}
			TArray<FString> Parts;
			Line.ParseIntoArray(Parts, TEXT(","), true);
			if (Parts.Num() >= 3)
			{
				const float X = FCString::Atof(*Parts[0]);
				const float Y = FCString::Atof(*Parts[1]);
				const float Z = FCString::Atof(*Parts[2]);
				StreetLampPositions.Add(FVector(X, Y, Z));
			}
		}
		if (StreetLampPositions.Num() > 0)
		{
			UE_LOG(LogTemp, Log, TEXT("[SektorCDayNightManager] Loaded %d street lamp positions from %s"),
				StreetLampPositions.Num(), *FullCsvPath);
			return;
		}
	}

	// Fallback 2: discover directly from HISM_SM_Strassenlaterne* actors in the world
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		AActor* Actor = *It;
		if (!IsValid(Actor))
		{
			continue;
		}
		TArray<UInstancedStaticMeshComponent*> ISMs;
		Actor->GetComponents<UInstancedStaticMeshComponent>(ISMs);
		for (UInstancedStaticMeshComponent* ISM : ISMs)
		{
			if (!ISM || !ISM->GetStaticMesh())
			{
				continue;
			}
			const FString MeshName = ISM->GetStaticMesh()->GetName().ToLower();
			if (!MeshName.Contains(TEXT("laterne")) && !MeshName.Contains(TEXT("lamp")))
			{
				continue;
			}
			const FBox BBox = ISM->GetStaticMesh()->GetBoundingBox();
			const FVector LocalHead(BBox.Max.X * 0.88f, 0.5f * (BBox.Min.Y + BBox.Max.Y), BBox.Max.Z - 22.0f);
			const int32 Count = ISM->GetInstanceCount();
			for (int32 i = 0; i < Count; ++i)
			{
				FTransform InstanceWorld;
				if (ISM->GetInstanceTransform(i, InstanceWorld, true))
				{
					StreetLampPositions.Add(InstanceWorld.TransformPosition(LocalHead));
				}
			}
		}
	}
}

void ASektorCDayNightManager::InitializeLampLightPool()
{
	if (LampLightPool.Num() > 0 || MaxActiveLampLights <= 0)
	{
		return;
	}

	LampLightPool.Reserve(MaxActiveLampLights);
	for (int32 i = 0; i < MaxActiveLampLights; ++i)
	{
		const FName CompName(*FString::Printf(TEXT("StreetLampSpot_%02d"), i));
		USpotLightComponent* Spot = NewObject<USpotLightComponent>(this, CompName);
		if (!Spot)
		{
			continue;
		}
		Spot->SetupAttachment(SceneRoot);
		Spot->SetMobility(EComponentMobility::Movable);
		Spot->SetIntensityUnits(ELightUnits::Lumens);
		Spot->SetIntensity(0.0f);
		Spot->SetAttenuationRadius(LampAttenuationRadiusCm);
		Spot->SetInnerConeAngle(32.0f);
		Spot->SetOuterConeAngle(74.0f);
		Spot->bUseTemperature = true;
		Spot->SetTemperature(LampColorTemperatureK);
		Spot->SetLightColor(FLinearColor(1.0f, 0.86f, 0.65f, 1.0f));
		Spot->SetCastShadows(false);
		Spot->SetCastVolumetricShadow(false);
		Spot->SetAffectTranslucentLighting(false);
		Spot->SetWorldRotation(FRotator(-90.0f, 0.0f, 0.0f));
		Spot->SetVisibility(false);
		Spot->RegisterComponent();

		LampLightPool.Add(Spot);
	}
}

void ASektorCDayNightManager::UpdateSunAndMoonLighting()
{
	// 1) Sun DirectionalLight (stays linked to SkyAtmosphere)
	if (IsValid(SunLight))
	{
		// Light forward vector points OPPOSITE to the direction toward the sun
		const float SunSkyYaw = NorthYawOffsetDeg + CurrentSunAzimuthDeg;
		const float LightYaw = FRotator::NormalizeAxis(SunSkyYaw + 180.0f);
		const float LightPitch = -CurrentSunElevationDeg;

		SunLight->SetActorRotation(FRotator(LightPitch, LightYaw, 0.0f));

		if (UDirectionalLightComponent* SunComp = Cast<UDirectionalLightComponent>(SunLight->GetLightComponent()))
		{
			// GE-71: December-normalized Chemnitz winter sun curve (peaks ~15.8 deg at noon)
			const float HorizonFactor = FMath::SmoothStep(-2.5f, 2.0f, CurrentSunElevationDeg);
			const float HighSunFactor = FMath::SmoothStep(0.0f, 12.0f, CurrentSunElevationDeg);
			const float EffectiveSunMax = FMath::Max(SunMaxIntensityLux, 13.5f);
			const float SunIntensity = EffectiveSunMax * HorizonFactor * FMath::Lerp(0.32f, 1.0f, HighSunFactor);

			// Crisp, bright winter daylight: 3100K at horizon -> 6100K clear winter noon
			const float SunTempK = FMath::Lerp(3100.0f, 6100.0f, FMath::SmoothStep(-1.0f, 11.0f, CurrentSunElevationDeg));

			SunComp->bUseTemperature = true;
			SunComp->SetTemperature(SunTempK);
			SunComp->SetIntensity(SunIntensity);
			SunComp->SetIndirectLightingIntensity(FMath::Lerp(1.55f, 1.85f, HighSunFactor)); // GE-71 strong snow-bounce indirect
			SunComp->SetVisibility(SunIntensity > 0.01f);
		}
	}

	// 2) Moon DirectionalLight (silvery-blue winter moonlight when sun is below horizon)
	if (MoonLightComponent)
	{
		const float MoonFactor = 1.0f - FMath::SmoothStep(-7.0f, -1.0f, CurrentSunElevationDeg);
		const float MoonIntensity = MoonMaxIntensityLux * MoonFactor;

		const float MoonAzimuth = FMath::Fmod(CurrentSunAzimuthDeg + 180.0f, 360.0f);
		const float MoonElevation = FMath::Clamp(-CurrentSunElevationDeg * 0.70f + 16.0f, 16.0f, 46.0f);
		const float MoonSkyYaw = NorthYawOffsetDeg + MoonAzimuth;
		const float MoonLightYaw = FRotator::NormalizeAxis(MoonSkyYaw + 180.0f);

		MoonLightComponent->SetWorldRotation(FRotator(-MoonElevation, MoonLightYaw, 0.0f));
		MoonLightComponent->SetLightColor(MoonLightColor);
		MoonLightComponent->SetIntensity(MoonIntensity);
		MoonLightComponent->SetVisibility(MoonIntensity > 0.005f);

		// GE-64: visible moon disc (StaticMeshActor tagged SC_MoonDisc) synced to MoonLight direction
		{
			static TWeakObjectPtr<AActor> MoonDisc;
			if (!MoonDisc.IsValid() && GetWorld())
			{
				for (TActorIterator<AActor> It(GetWorld()); It; ++It)
				{
					if (It->ActorHasTag(FName(TEXT("SC_MoonDisc")))) { MoonDisc = *It; break; }
				}
			}
			if (AActor* Disc = MoonDisc.Get())
			{
				const FVector ToMoon = -MoonLightComponent->GetForwardVector();
				Disc->SetActorLocation(GetActorLocation() + ToMoon * 160000.0f);
				Disc->SetActorRotation(ToMoon.Rotation());
				const float DiscAlpha = 1.0f - FMath::SmoothStep(-6.0f, 2.0f, CurrentSunElevationDeg);
				if (UMeshComponent* Prim = Cast<UMeshComponent>(Disc->GetRootComponent()))
				{
					Prim->SetScalarParameterValueOnMaterials(FName(TEXT("Brightness")), DiscAlpha);
					Prim->SetVisibility(DiscAlpha > 0.02f);
				}
			}
		}

	}
}

void ASektorCDayNightManager::UpdateAtmosphereAndFog()
{
	// GE-71: Bright, open December winter daylight (12..16 deg noon) while preserving moody dusk & night
	const float Elev = CurrentSunElevationDeg;
	const float DayFactor = FMath::SmoothStep(-5.0f, 8.0f, Elev);
	const float NoonFactor = FMath::SmoothStep(2.0f, 12.0f, Elev);
	const float TwilightBump = FMath::SmoothStep(-8.0f, -3.0f, Elev) * (1.0f - FMath::SmoothStep(4.0f, 10.0f, Elev));

	// SkyLight: strong open winter sky + bright snow ground-bounce at midday, dark atmospheric night
	if (IsValid(SkyLight))
	{
		if (USkyLightComponent* SkyComp = SkyLight->GetLightComponent())
		{
			const float EffectiveSkyDay = FMath::Max(SkyLightDayIntensity, 6.5f);
			const float BaseSky = FMath::Lerp(SkyLightNightIntensity, EffectiveSkyDay, DayFactor);
			const float TargetSkyIntensity = BaseSky + 0.35f * TwilightBump;
			SkyComp->SetIntensity(TargetSkyIntensity);
			SkyComp->SetIndirectLightingIntensity(FMath::Lerp(1.15f, 2.25f, DayFactor));
			SkyComp->bLowerHemisphereIsBlack = false;
			const FLinearColor SnowBounceDay(0.90f, 0.94f, 1.00f, 1.0f);
			const FLinearColor SnowBounceDusk(0.32f, 0.35f, 0.46f, 1.0f);
			const FLinearColor SnowBounceNight(0.035f, 0.045f, 0.075f, 1.0f);
			const FLinearColor Lower = (Elev >= 0.0f)
				? FMath::Lerp(SnowBounceDusk, SnowBounceDay, FMath::SmoothStep(0.0f, 10.0f, Elev))
				: FMath::Lerp(SnowBounceNight, SnowBounceDusk, FMath::SmoothStep(-9.0f, 0.0f, Elev));
			SkyComp->SetLowerHemisphereColor(Lower);
		}
	}

	// ExponentialHeightFog: crisp airy winter midday haze -> warm-blue twilight -> deep Noir night blue
	if (IsValid(HeightFog))
	{
		if (UExponentialHeightFogComponent* FogComp = HeightFog->GetComponent())
		{
			const FLinearColor DayFog(0.76f, 0.85f, 0.96f, 1.0f);
			const FLinearColor DuskFog(0.58f, 0.50f, 0.60f, 1.0f);
			const FLinearColor NightFog(0.032f, 0.052f, 0.105f, 1.0f);

			FLinearColor TargetFog;
			if (Elev >= 0.0f)
			{
				const float T = FMath::SmoothStep(0.0f, 10.0f, Elev);
				TargetFog = FMath::Lerp(DuskFog, DayFog, T);
			}
			else
			{
				const float T = FMath::SmoothStep(-10.0f, 0.0f, Elev);
				TargetFog = FMath::Lerp(NightFog, DuskFog, T);
			}

			FogComp->SetFogInscatteringColor(TargetFog);
			FogComp->SetFogDensity(FMath::Lerp(0.015f, 0.0045f, NoonFactor));
			FogComp->SetFogMaxOpacity(FMath::Lerp(0.32f, 0.16f, NoonFactor));
			FogComp->SetStartDistance(FMath::Lerp(1200.0f, 3800.0f, NoonFactor));
		}
	}
}

void ASektorCDayNightManager::UpdateMPCParameters()
{
	UWorld* World = GetWorld();
	if (!World || !DayNightMPC)
	{
		return;
	}

	UKismetMaterialLibrary::SetScalarParameterValue(World, DayNightMPC, TEXT("NightFactor"), CurrentNightFactor);
	UKismetMaterialLibrary::SetScalarParameterValue(World, DayNightMPC, TEXT("LampEmissiveStrength"), LampEmissiveStrength);
	UKismetMaterialLibrary::SetVectorParameterValue(World, DayNightMPC, TEXT("LampEmissiveColor"), LampEmissiveColor);
}

void ASektorCDayNightManager::UpdateLampLightPool()
{
	if (LampLightPool.Num() == 0)
	{
		ActivePoolLightCount = 0;
		return;
	}

	// Daytime: all pooled dynamic lights completely off (0 GPU cost)
	if (CurrentNightFactor <= 0.01f || StreetLampPositions.Num() == 0)
	{
		for (USpotLightComponent* Spot : LampLightPool)
		{
			if (Spot && Spot->IsVisible())
			{
				Spot->SetIntensity(0.0f);
				Spot->SetVisibility(false);
			}
		}
		ActivePoolLightCount = 0;
		return;
	}

	// Determine viewer location (camera preferred, fallback to pawn)
	FVector ViewerLoc = FVector::ZeroVector;
	bool bHasViewer = false;
	if (UWorld* World = GetWorld())
	{
		if (APlayerController* PC = World->GetFirstPlayerController())
		{
			if (PC->PlayerCameraManager)
			{
				ViewerLoc = PC->PlayerCameraManager->GetCameraLocation();
				bHasViewer = true;
			}
			else if (APawn* Pawn = PC->GetPawn())
			{
				ViewerLoc = Pawn->GetActorLocation();
				bHasViewer = true;
			}
		}
	}
	if (!bHasViewer)
	{
		ViewerLoc = GetActorLocation();
	}

	const float MaxDistSq = MaxLampLightDistanceCm * MaxLampLightDistanceCm;
	struct FLampCandidate
	{
		int32 Index;
		float DistSq;
	};
	TArray<FLampCandidate> Candidates;
	Candidates.Reserve(48);

	for (int32 i = 0; i < StreetLampPositions.Num(); ++i)
	{
		const float DistSq = FVector::DistSquared(ViewerLoc, StreetLampPositions[i]);
		if (DistSq <= MaxDistSq)
		{
			Candidates.Add({ i, DistSq });
		}
	}

	Candidates.Sort([](const FLampCandidate& A, const FLampCandidate& B)
	{
		return A.DistSq < B.DistSq;
	});

	const int32 NumToActivate = FMath::Min(Candidates.Num(), LampLightPool.Num());
	int32 ActuallyVisible = 0;

	for (int32 PoolIdx = 0; PoolIdx < LampLightPool.Num(); ++PoolIdx)
	{
		USpotLightComponent* Spot = LampLightPool[PoolIdx];
		if (!Spot)
		{
			continue;
		}

		if (PoolIdx < NumToActivate)
		{
			const FVector& LampPos = StreetLampPositions[Candidates[PoolIdx].Index];
			const float Dist = FMath::Sqrt(Candidates[PoolIdx].DistSq);

			// Smooth fade-out at outer edge of pool radius so lights never pop
			const float DistFade = 1.0f - FMath::SmoothStep(LampFadeStartDistanceCm, MaxLampLightDistanceCm, Dist);

			// Per-lamp deterministic stagger during twilight (0.0 .. 0.25)
			const float Stagger = ComputeLampTurnOnOffset(LampPos);
			const float LocalNight = FMath::Clamp((CurrentNightFactor - Stagger) / 0.75f, 0.0f, 1.0f);

			const float FinalIntensity = LampLightIntensityLumens * LocalNight * DistFade;
			if (FinalIntensity > 10.0f)
			{
				Spot->SetWorldLocation(LampPos);
				Spot->SetIntensity(FinalIntensity);
				Spot->SetCastShadows(PoolIdx < NearestShadowLampCount);
				if (!Spot->IsVisible())
				{
					Spot->SetVisibility(true);
				}
				++ActuallyVisible;
				continue;
			}
		}

		if (Spot->IsVisible())
		{
			Spot->SetIntensity(0.0f);
			Spot->SetVisibility(false);
		}
	}

	ActivePoolLightCount = ActuallyVisible;
}

void ASektorCDayNightManager::HandleDebugInput()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	APlayerController* PC = World->GetFirstPlayerController();
	if (!PC)
	{
		return;
	}

	// F6: cycle time-lapse speed (1x -> 30x -> 120x)
	if (PC->WasInputKeyJustPressed(EKeys::F6))
	{
		static const float SpeedPresets[3] = { 1.0f, 30.0f, 120.0f };
		SpeedPresetIndex = (SpeedPresetIndex + 1) % 3;
		TimeScaleMultiplier = SpeedPresets[SpeedPresetIndex];
		ShowTimeFeedback(TEXT("Zeitraffer"), FColor::Cyan);
	}

	// F7: jump through iconic Chemnitz winter times of day
	if (PC->WasInputKeyJustPressed(EKeys::F7))
	{
		static const float TimePresets[4] = { 8.25f, 12.50f, 16.00f, 21.50f };
		static const TCHAR* PresetNames[4] = {
			TEXT("Morgen (08:15)"),
			TEXT("Wintermittag (12:30)"),
			TEXT("Daemmerung (16:00)"),
			TEXT("Nacht (21:30)")
		};
		TimePresetIndex = (TimePresetIndex + 1) % 4;
		// Jumping "backwards" on the clock (e.g. 21:30 -> 08:15) means the next morning
		if (TimePresets[TimePresetIndex] < TimeOfDayHours)
		{
			AdvanceCalendarDays(1);
		}
		SetTimeOfDay(TimePresets[TimePresetIndex]);
		ShowTimeFeedback(PresetNames[TimePresetIndex], FColor::Yellow);
	}

	// L: cycle vehicle headlight mode (Auto -> An -> Aus)
	if (PC->WasInputKeyJustPressed(EKeys::L))
	{
		CycleVehicleHeadlightMode();
	}
}

void ASektorCDayNightManager::ShowTimeFeedback(const FString& Prefix, FColor Color) const
{
	if (!GEngine)
	{
		return;
	}
	const int32 Hours = FMath::FloorToInt(TimeOfDayHours) % 24;
	const int32 Minutes = FMath::FloorToInt((TimeOfDayHours - FMath::FloorToFloat(TimeOfDayHours)) * 60.0f) % 60;
	const TCHAR* LampState = (CurrentNightFactor > 0.05f) ? TEXT("AN") : TEXT("AUS");
	const int32 LampPct = FMath::RoundToInt(CurrentNightFactor * 100.0f);

	const FString Msg = FString::Printf(
		TEXT("[Sektor C | %s] %02d:%02d Uhr | Sonne: %+.1f deg | Laternen: %s (%d%%, Pool: %d) | Tempo: %.0fx"),
		*Prefix, Hours, Minutes, CurrentSunElevationDeg, LampState, LampPct, ActivePoolLightCount, TimeScaleMultiplier);

	GEngine->AddOnScreenDebugMessage(75701, 4.5f, Color, Msg);
}

float ASektorCDayNightManager::ComputeLampTurnOnOffset(const FVector& Pos)
{
	const float Hash = FMath::Frac(FMath::Sin(Pos.X * 0.0129898f + Pos.Y * 0.078233f) * 43758.5453f);
	return FMath::Abs(Hash) * 0.25f;
}

// ==================== Calendar ====================

void ASektorCDayNightManager::ResetCalendarToStart()
{
	CurrentYear = FMath::Clamp(StartYear, 1900, 2999);
	const int32 DaysInYear = FDateTime::IsLeapYear(CurrentYear) ? 366 : 365;
	DayOfYear = FMath::Clamp(StartDayOfYear, 1, DaysInYear);
	UpdateCalendarFields();
}

void ASektorCDayNightManager::UpdateCalendarFields()
{
	const int32 DaysInYear = FDateTime::IsLeapYear(CurrentYear) ? 366 : 365;
	DayOfYear = FMath::Clamp(DayOfYear, 1, DaysInYear);
	const FDateTime Date = FDateTime(CurrentYear, 1, 1) + FTimespan::FromDays(DayOfYear - 1);
	CurrentMonth = Date.GetMonth();
	CurrentDay = Date.GetDay();
}

void ASektorCDayNightManager::AdvanceCalendarDays(int32 Days)
{
	while (Days > 0)
	{
		++DayOfYear;
		if (DayOfYear > (FDateTime::IsLeapYear(CurrentYear) ? 366 : 365))
		{
			DayOfYear = 1;
			++CurrentYear;
		}
		--Days;
	}
	while (Days < 0)
	{
		--DayOfYear;
		if (DayOfYear < 1)
		{
			--CurrentYear;
			DayOfYear = FDateTime::IsLeapYear(CurrentYear) ? 366 : 365;
		}
		++Days;
	}
	UpdateCalendarFields();
}

FDateTime ASektorCDayNightManager::GetCurrentDateTime() const
{
	const int32 TotalMinutes = FMath::Clamp(FMath::FloorToInt(TimeOfDayHours * 60.0f), 0, 24 * 60 - 1);
	return FDateTime(CurrentYear, FMath::Clamp(CurrentMonth, 1, 12), FMath::Max(1, CurrentDay), TotalMinutes / 60, TotalMinutes % 60, 0);
}

FString ASektorCDayNightManager::GetFormattedTimeString() const
{
	const int32 TotalMinutes = FMath::Clamp(FMath::FloorToInt(TimeOfDayHours * 60.0f), 0, 24 * 60 - 1);
	return FString::Printf(TEXT("%02d:%02d"), TotalMinutes / 60, TotalMinutes % 60);
}

FString ASektorCDayNightManager::GetFormattedDateString() const
{
	static const TCHAR* Weekdays[7] = { TEXT("Mo"), TEXT("Di"), TEXT("Mi"), TEXT("Do"), TEXT("Fr"), TEXT("Sa"), TEXT("So") };
	static const TCHAR* Months[12] = {
		TEXT("Jan."), TEXT("Feb."), TEXT("M\u00E4rz"), TEXT("Apr."), TEXT("Mai"), TEXT("Juni"),
		TEXT("Juli"), TEXT("Aug."), TEXT("Sep."), TEXT("Okt."), TEXT("Nov."), TEXT("Dez.")
	};
	const FDateTime Date(CurrentYear, FMath::Clamp(CurrentMonth, 1, 12), FMath::Max(1, CurrentDay));
	const int32 Wd = static_cast<int32>(Date.GetDayOfWeek()); // Monday = 0
	return FString::Printf(TEXT("%s, %d. %s %d"), Weekdays[Wd % 7], CurrentDay, Months[FMath::Clamp(CurrentMonth, 1, 12) - 1], CurrentYear);
}

// ==================== Vehicle Headlights & Taillights ====================

void ASektorCDayNightManager::DiscoverAndAttachVehicleLights()
{
	UWorld* World = GetWorld();
	if (!World || !World->IsGameWorld())
	{
		return;
	}

	// Prune any destroyed vehicles
	VehicleLightRigs.RemoveAll([](const FSektorCVehicleLightRig& Rig)
	{
		return !Rig.VehicleActor.IsValid();
	});

	// Calibrated local coordinates from BP_Auto_Salzstrasse37 (SKM_SportsCar / SM_SportsCar / SM_SportsCar_Glass):
	// Forward = +X, Left = -Y, Right = +Y, Up = +Z.
	// Glass lens housing spans X=[-216.3..+218.7], Y=[-94.7..+94.7], Z=[7.8..73.9]; Chassis X=[-223.3..+247.5].
	const FVector HeadlightPosL(222.0f, -69.5f, 65.0f);
	const FVector HeadlightPosR(222.0f,  69.5f, 65.0f);
	const FRotator HeadlightRotL(-6.0f, -3.0f, 0.0f);
	const FRotator HeadlightRotR(-6.0f,  3.0f, 0.0f);
	const FVector HeadlightGlowPosL(223.0f, -69.5f, 65.0f);
	const FVector HeadlightGlowPosR(223.0f,  69.5f, 65.0f);
	const FVector TaillightPosL(-226.0f, -72.0f, 72.0f);
	const FVector TaillightPosR(-226.0f,  72.0f, 72.0f);

	for (TActorIterator<AWheeledVehiclePawn> It(World); It; ++It)
	{
		AWheeledVehiclePawn* Vehicle = *It;
		if (!IsValid(Vehicle))
		{
			continue;
		}

		const bool bAlreadyTracked = VehicleLightRigs.ContainsByPredicate([Vehicle](const FSektorCVehicleLightRig& Rig)
		{
			return Rig.VehicleActor.Get() == Vehicle;
		});
		if (bAlreadyTracked)
		{
			continue;
		}

		USceneComponent* AttachParent = Vehicle->GetMesh();
		if (!AttachParent)
		{
			AttachParent = Vehicle->GetRootComponent();
		}
		if (!AttachParent)
		{
			continue;
		}

		FSektorCVehicleLightRig Rig;
		Rig.VehicleActor = Vehicle;

		// Reuse existing template Headlight_L / Headlight_R SpotLightComponents if present on BP_VehicleAdvSportsCar
		TArray<USpotLightComponent*> ExistingSpots;
		Vehicle->GetComponents<USpotLightComponent>(ExistingSpots);
		for (USpotLightComponent* Spot : ExistingSpots)
		{
			if (!Spot)
			{
				continue;
			}
			const FString CompName = Spot->GetName();
			if (!Rig.HeadlightL && CompName.Contains(TEXT("Headlight_L")))
			{
				Rig.HeadlightL = Spot;
			}
			else if (!Rig.HeadlightR && CompName.Contains(TEXT("Headlight_R")))
			{
				Rig.HeadlightR = Spot;
			}
		}

		auto ConfigureHeadlight = [this, Vehicle, AttachParent](
			TObjectPtr<USpotLightComponent>& OutSpot, const TCHAR* Name, const FVector& Loc, const FRotator& Rot)
		{
			if (!OutSpot)
			{
				USpotLightComponent* NewSpot = NewObject<USpotLightComponent>(Vehicle, FName(Name));
				NewSpot->SetMobility(EComponentMobility::Movable);
				NewSpot->AttachToComponent(AttachParent, FAttachmentTransformRules::KeepRelativeTransform);
				NewSpot->RegisterComponent();
				OutSpot = NewSpot;
			}
			OutSpot->SetMobility(EComponentMobility::Movable);
			OutSpot->SetRelativeLocation(Loc);
			OutSpot->SetRelativeRotation(Rot);
			OutSpot->SetIntensityUnits(ELightUnits::Lumens);
			OutSpot->SetIntensity(0.0f);
			OutSpot->SetLightColor(FLinearColor::White);
			OutSpot->bUseTemperature = true;
			OutSpot->SetTemperature(VehicleHeadlightTemperatureK);
			OutSpot->SetAttenuationRadius(VehicleHeadlightAttenuationRadiusCm);
			OutSpot->SetInnerConeAngle(VehicleHeadlightInnerConeDeg);
			OutSpot->SetOuterConeAngle(VehicleHeadlightOuterConeDeg);
			OutSpot->SetCastShadows(true);
			OutSpot->SetVisibility(false);
		};

		ConfigureHeadlight(Rig.HeadlightL, TEXT("SC_HeadlightL"), HeadlightPosL, HeadlightRotL);
		ConfigureHeadlight(Rig.HeadlightR, TEXT("SC_HeadlightR"), HeadlightPosR, HeadlightRotR);

		auto CreatePointLight = [Vehicle, AttachParent](
			const TCHAR* Name, const FVector& Loc, float RadiusCm, const FLinearColor& Color, bool bUseTemp, float TempK) -> UPointLightComponent*
		{
			UPointLightComponent* Pt = NewObject<UPointLightComponent>(Vehicle, FName(Name));
			Pt->SetMobility(EComponentMobility::Movable);
			Pt->AttachToComponent(AttachParent, FAttachmentTransformRules::KeepRelativeTransform);
			Pt->SetRelativeLocation(Loc);
			Pt->SetIntensityUnits(ELightUnits::Lumens);
			Pt->SetIntensity(0.0f);
			Pt->SetLightColor(Color);
			Pt->bUseTemperature = bUseTemp;
			if (bUseTemp)
			{
				Pt->SetTemperature(TempK);
			}
			Pt->SetAttenuationRadius(RadiusCm);
			Pt->SetCastShadows(false);
			Pt->SetVisibility(false);
			Pt->RegisterComponent();
			return Pt;
		};

		// Subtle lens-fill glow right in front of the headlight glass so the lenses visibly shine
		Rig.HeadlightGlowL = CreatePointLight(TEXT("SC_HeadlightGlowL"), HeadlightGlowPosL,
			VehicleHeadlightGlowRadiusCm, FLinearColor::White, true, VehicleHeadlightTemperatureK);
		Rig.HeadlightGlowR = CreatePointLight(TEXT("SC_HeadlightGlowR"), HeadlightGlowPosR,
			VehicleHeadlightGlowRadiusCm, FLinearColor::White, true, VehicleHeadlightTemperatureK);

		// Subtle Noir-red rear taillights
		Rig.TaillightL = CreatePointLight(TEXT("SC_TaillightL"), TaillightPosL,
			VehicleTaillightAttenuationRadiusCm, VehicleTaillightColor, false, 6500.0f);
		Rig.TaillightR = CreatePointLight(TEXT("SC_TaillightR"), TaillightPosR,
			VehicleTaillightAttenuationRadiusCm, VehicleTaillightColor, false, 6500.0f);

		VehicleLightRigs.Add(Rig);
		UE_LOG(LogTemp, Log, TEXT("[SektorCDayNightManager] Attached vehicle light rig to %s"), *Vehicle->GetName());
	}
}

void ASektorCDayNightManager::UpdateVehicleLights()
{
	float TargetFactor = 0.0f;
	switch (VehicleHeadlightMode)
	{
	case ESektorCVehicleHeadlightMode::Auto:
	{
		const float Denom = FMath::Max(0.01f, VehicleHeadlightNightFull - VehicleHeadlightNightStart);
		TargetFactor = FMath::Clamp((CurrentNightFactor - VehicleHeadlightNightStart) / Denom, 0.0f, 1.0f);
		break;
	}
	case ESektorCVehicleHeadlightMode::ForceOn:
		TargetFactor = 1.0f;
		break;
	case ESektorCVehicleHeadlightMode::ForceOff:
	default:
		TargetFactor = 0.0f;
		break;
	}

	CurrentVehicleLightFactor = TargetFactor;
	const bool bShouldBeVisible = (TargetFactor > 0.001f);
	const float SmoothCurve = bShouldBeVisible ? FMath::InterpEaseInOut(0.0f, 1.0f, TargetFactor, 1.6f) : 0.0f;

	const float SpotIntensity = VehicleHeadlightIntensityLumens * SmoothCurve;
	const float GlowIntensity = VehicleHeadlightGlowIntensityLumens * SmoothCurve;
	const float TailIntensity = VehicleTaillightIntensityLumens * SmoothCurve;

	for (FSektorCVehicleLightRig& Rig : VehicleLightRigs)
	{
		if (!Rig.VehicleActor.IsValid())
		{
			continue;
		}

		auto ApplyLight = [bShouldBeVisible](ULocalLightComponent* Light, float Intensity)
		{
			if (!Light)
			{
				return;
			}
			if (Light->IsVisible() != bShouldBeVisible)
			{
				Light->SetVisibility(bShouldBeVisible);
			}
			if (bShouldBeVisible)
			{
				Light->SetIntensity(Intensity);
			}
		};

		ApplyLight(Rig.HeadlightL, SpotIntensity);
		ApplyLight(Rig.HeadlightR, SpotIntensity);
		ApplyLight(Rig.HeadlightGlowL, GlowIntensity);
		ApplyLight(Rig.HeadlightGlowR, GlowIntensity);
		ApplyLight(Rig.TaillightL, TailIntensity);
		ApplyLight(Rig.TaillightR, TailIntensity);
	}
}

void ASektorCDayNightManager::CycleVehicleHeadlightMode()
{
	switch (VehicleHeadlightMode)
	{
	case ESektorCVehicleHeadlightMode::Auto:
		VehicleHeadlightMode = ESektorCVehicleHeadlightMode::ForceOn;
		break;
	case ESektorCVehicleHeadlightMode::ForceOn:
		VehicleHeadlightMode = ESektorCVehicleHeadlightMode::ForceOff;
		break;
	case ESektorCVehicleHeadlightMode::ForceOff:
	default:
		VehicleHeadlightMode = ESektorCVehicleHeadlightMode::Auto;
		break;
	}

	UpdateVehicleLights();

	if (GEngine)
	{
		FString ModeText;
		FColor MsgColor = FColor::Yellow;
		switch (VehicleHeadlightMode)
		{
		case ESektorCVehicleHeadlightMode::Auto:
			ModeText = FString::Printf(TEXT("AUTO (%s)"), (CurrentVehicleLightFactor > 0.001f) ? TEXT("AN") : TEXT("AUS"));
			MsgColor = FColor::Yellow;
			break;
		case ESektorCVehicleHeadlightMode::ForceOn:
			ModeText = TEXT("AN");
			MsgColor = FColor::Green;
			break;
		case ESektorCVehicleHeadlightMode::ForceOff:
		default:
			ModeText = TEXT("AUS");
			MsgColor = FColor::Silver;
			break;
		}
		GEngine->AddOnScreenDebugMessage(75702, 3.0f, MsgColor,
			FString::Printf(TEXT("[Sektor C] Scheinwerfer: %s"), *ModeText));
	}
}
