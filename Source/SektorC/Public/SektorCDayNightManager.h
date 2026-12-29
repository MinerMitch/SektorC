#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCDayNightManager.generated.h"

class ADirectionalLight;
class ASkyLight;
class AExponentialHeightFog;
class UDirectionalLightComponent;
class USpotLightComponent;
class UPointLightComponent;
class UMaterialParameterCollection;

/**
 * Astronomical Day/Night Cycle & Dynamic Street Lamp Manager for Sektor C (Chemnitz, 50.83 N / 12.92 E).
 * Standalone actor - does not modify SektorCHUD or SektorCPlayerController.
 *
 * Runtime test keys:
 *   F6 - Cycle time-lapse speed (1x / 30x / 120x)
 *   F7 - Jump through presets (08:15 Morning, 12:30 Noon, 16:00 Dusk, 21:30 Night)
 *   L  - Cycle vehicle headlights (Auto / An / Aus)
 */
UENUM(BlueprintType)
enum class ESektorCVehicleHeadlightMode : uint8
{
	Auto     UMETA(DisplayName = "Auto"),
	ForceOn  UMETA(DisplayName = "An"),
	ForceOff UMETA(DisplayName = "Aus")
};

USTRUCT()
struct FSektorCVehicleLightRig
{
	GENERATED_BODY()

	UPROPERTY(Transient)
	TWeakObjectPtr<AActor> VehicleActor;

	UPROPERTY(Transient)
	TObjectPtr<USpotLightComponent> HeadlightL = nullptr;

	UPROPERTY(Transient)
	TObjectPtr<USpotLightComponent> HeadlightR = nullptr;

	UPROPERTY(Transient)
	TObjectPtr<UPointLightComponent> HeadlightGlowL = nullptr;

	UPROPERTY(Transient)
	TObjectPtr<UPointLightComponent> HeadlightGlowR = nullptr;

	UPROPERTY(Transient)
	TObjectPtr<UPointLightComponent> TaillightL = nullptr;

	UPROPERTY(Transient)
	TObjectPtr<UPointLightComponent> TaillightR = nullptr;
};

UCLASS(Blueprintable)
class SEKTORC_API ASektorCDayNightManager : public AActor
{
	GENERATED_BODY()

public:
	ASektorCDayNightManager();

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

	/** Immediately recalculates sun/moon position, atmosphere, MPC_DayNight, and lamp pool for TimeOfDayHours. */
	UFUNCTION(BlueprintCallable, CallInEditor, Category = "SektorC|DayNight")
	void ApplyLightingForCurrentTime();

	/** Sets TimeOfDayHours (0..24) and immediately applies lighting. */
	UFUNCTION(BlueprintCallable, Category = "SektorC|DayNight")
	void SetTimeOfDay(float NewTimeHours);

	/** Computes astronomical sun elevation (deg) and azimuth (deg, 0=N, 90=E, 180=S, 270=W) for a given local hour. */
	UFUNCTION(BlueprintCallable, BlueprintPure, Category = "SektorC|DayNight")
	void ComputeSunAngles(float LocalTimeHours, float& OutElevationDeg, float& OutAzimuthDeg) const;

	// ==================== Location & Calendar (Chemnitz Winter) ====================

	/** Geographic latitude in degrees North (Chemnitz = 50.83). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Astronomy")
	float LatitudeDeg = 50.83f;

	/** Geographic longitude in degrees East (Chemnitz = 12.92). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Astronomy")
	float LongitudeDeg = 12.92f;

	/** Local timezone offset from UTC in hours (MEZ = +1.0). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Astronomy")
	float TimeZoneOffsetHours = 1.0f;

	/** Day of year (1..365). Default 355 = December 21 (Winter solstice, solar declination ~ -23.4 deg). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Astronomy", meta = (ClampMin = "1", ClampMax = "366"))
	int32 DayOfYear = 355;

	/** Calendar year at BeginPlay (no fixed year in GDD -> 2026, "Chemnitz von heute"). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Calendar", meta = (ClampMin = "1900", ClampMax = "2999"))
	int32 StartYear = 2026;

	/** Day of year at BeginPlay (355 = 21. Dezember in non-leap years, Wintersonnenwende). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Calendar", meta = (ClampMin = "1", ClampMax = "366"))
	int32 StartDayOfYear = 355;

	/** Current in-game calendar year (advances on 31.12. -> 01.01.). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Calendar")
	int32 CurrentYear = 2026;

	/** Current month 1..12 (derived from DayOfYear + CurrentYear). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Calendar")
	int32 CurrentMonth = 12;

	/** Current day of month 1..31 (derived from DayOfYear + CurrentYear). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Calendar")
	int32 CurrentDay = 21;

	// ==================== HUD Getters ====================

	/** "HH:MM" (24h). */
	UFUNCTION(BlueprintCallable, BlueprintPure, Category = "SektorC|Calendar")
	FString GetFormattedTimeString() const;

	/** German date with weekday, e.g. "Mo, 21. Dez. 2026". */
	UFUNCTION(BlueprintCallable, BlueprintPure, Category = "SektorC|Calendar")
	FString GetFormattedDateString() const;

	UFUNCTION(BlueprintCallable, BlueprintPure, Category = "SektorC|Calendar")
	FDateTime GetCurrentDateTime() const;

	UFUNCTION(BlueprintCallable, BlueprintPure, Category = "SektorC|Time")
	float GetTimeScaleMultiplier() const { return TimeScaleMultiplier; }

	UFUNCTION(BlueprintCallable, BlueprintPure, Category = "SektorC|Time")
	float GetNightFactor() const { return CurrentNightFactor; }

	UFUNCTION(BlueprintCallable, BlueprintPure, Category = "SektorC|Time")
	bool IsNightTime() const { return CurrentNightFactor >= 0.5f; }

	/** Advances (+1) or rewinds (-1) the calendar by one day incl. month/year change and leap years. */
	UFUNCTION(BlueprintCallable, Category = "SektorC|Calendar")
	void AdvanceCalendarDays(int32 Days = 1);

	/** UE World Yaw offset for geographic North (-90 deg => North = -Y, East = +X, South = +Y, West = -X). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Astronomy")
	float NorthYawOffsetDeg = -90.0f;

	// ==================== Time Cycle ====================

	/** Real-time minutes for a full 24h in-game day (default 36 min = 1.5 real min per in-game hour). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Time", meta = (ClampMin = "0.5", ClampMax = "1440.0"))
	float DayLengthMinutes = 36.0f;

	/** Initial in-game time in hours at BeginPlay (default 15.0 = 15:00 winter afternoon). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Time", meta = (ClampMin = "0.0", ClampMax = "23.99"))
	float StartTimeHours = 15.0f;

	/** Current in-game time in hours (0.0 - 24.0). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Time", meta = (ClampMin = "0.0", ClampMax = "24.0"))
	float TimeOfDayHours = 15.0f;

	/** Current speed multiplier (1x, 30x, 120x via F6). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Time", meta = (ClampMin = "0.0", ClampMax = "500.0"))
	float TimeScaleMultiplier = 1.0f;

	/** Pause automatic time progression. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Time")
	bool bPauseCycle = false;

	// ==================== Live Readout ====================

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Status")
	float CurrentSunElevationDeg = 0.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Status")
	float CurrentSunAzimuthDeg = 180.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Status")
	float CurrentNightFactor = 0.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Status")
	int32 ActivePoolLightCount = 0;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Status")
	float CurrentVehicleLightFactor = 0.0f;

	// ==================== Scene Lighting References (auto-discovered if null) ====================

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Lighting")
	TObjectPtr<ADirectionalLight> SunLight = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Lighting")
	TObjectPtr<ASkyLight> SkyLight = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Lighting")
	TObjectPtr<AExponentialHeightFog> HeightFog = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Lighting")
	float SunMaxIntensityLux = 11.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Lighting")
	float MoonMaxIntensityLux = 0.38f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Lighting")
	FLinearColor MoonLightColor = FLinearColor(0.68f, 0.80f, 1.0f, 1.0f);

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Lighting")
	float SkyLightDayIntensity = 1.15f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Lighting")
	float SkyLightNightIntensity = 0.24f;

	// ==================== Street Lamps (Stage A MPC + Stage B Dynamic Pool) ====================

	/** Material Parameter Collection driving global street lamp emissive glow. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|StreetLamps")
	TObjectPtr<UMaterialParameterCollection> DayNightMPC = nullptr;

	/** Warm sodium-vapor / amber glow color written to MPC_DayNight. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|StreetLamps")
	FLinearColor LampEmissiveColor = FLinearColor(1.0f, 0.68f, 0.28f, 1.0f);

	/** Peak emissive multiplier for lamp glass at full night. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|StreetLamps")
	float LampEmissiveStrength = 18.0f;

	/** World-space positions of all street lamp heads in L_Schlossberg. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|StreetLamps")
	TArray<FVector> StreetLampPositions;

	/** Relative path under ProjectContentDir to optional CSV fallback ("SektorC/Data/StreetLampPositions.csv"). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|StreetLamps")
	FString LampPositionsCsvRelativePath = TEXT("SektorC/Data/StreetLampPositions.csv");

	/** Number of pooled dynamic SpotLights moved to the closest street lamps around the player at night. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|StreetLamps", meta = (ClampMin = "0", ClampMax = "40"))
	int32 MaxActiveLampLights = 20;

	/** How many of the closest active street lamps cast dynamic shadows (0..4 recommended for RTX 3060 6GB). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|StreetLamps", meta = (ClampMin = "0", ClampMax = "6"))
	int32 NearestShadowLampCount = 2;

	/** Maximum distance (cm) from player/camera for dynamic lamp pool lights (default 9500 cm = 95 m). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|StreetLamps")
	float MaxLampLightDistanceCm = 9500.0f;

	/** Distance (cm) where smooth fade-out begins (default 7000 cm = 70 m). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|StreetLamps")
	float LampFadeStartDistanceCm = 7000.0f;

	/** Peak intensity of each pooled street lamp SpotLight in Lumens. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|StreetLamps")
	float LampLightIntensityLumens = 9500.0f;

	/** Attenuation radius of each pooled street lamp SpotLight in cm. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|StreetLamps")
	float LampAttenuationRadiusCm = 1650.0f;

	/** Color temperature of pooled street lamps in Kelvin (warm sodium/amber ~ 2700K). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|StreetLamps")
	float LampColorTemperatureK = 2700.0f;

	// ==================== Vehicle Headlights & Taillights ====================

	/** Cycles vehicle headlight mode: Auto -> ForceOn -> ForceOff. */
	UFUNCTION(BlueprintCallable, Category = "SektorC|VehicleLights")
	void CycleVehicleHeadlightMode();

	/** Current vehicle headlight mode (Auto follows NightFactor, L toggles manually). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights")
	ESektorCVehicleHeadlightMode VehicleHeadlightMode = ESektorCVehicleHeadlightMode::Auto;

	/** NightFactor threshold where automatic vehicle lights start ramping up. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights", meta = (ClampMin = "0.0", ClampMax = "0.95"))
	float VehicleHeadlightNightStart = 0.15f;

	/** NightFactor where automatic vehicle lights reach full brightness. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights", meta = (ClampMin = "0.05", ClampMax = "1.0"))
	float VehicleHeadlightNightFull = 0.50f;

	/** Peak intensity of each front headlight SpotLight in Lumens. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights")
	float VehicleHeadlightIntensityLumens = 44000.0f;

	/** Front headlight reach in cm (5200 cm = 52 m). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights")
	float VehicleHeadlightAttenuationRadiusCm = 5200.0f;

	/** Warm halogen headlight color temperature in Kelvin. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights")
	float VehicleHeadlightTemperatureK = 4300.0f;

	/** Front headlight inner cone angle in degrees. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights")
	float VehicleHeadlightInnerConeDeg = 16.0f;

	/** Front headlight outer cone angle in degrees. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights")
	float VehicleHeadlightOuterConeDeg = 40.0f;

	/** Small lens-fill PointLight intensity right in front of each headlight lens (Lumens). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights")
	float VehicleHeadlightGlowIntensityLumens = 420.0f;

	/** Radius of the front headlight lens-fill PointLight in cm. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights")
	float VehicleHeadlightGlowRadiusCm = 120.0f;

	/** Peak intensity of each rear taillight PointLight in Lumens. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights")
	float VehicleTaillightIntensityLumens = 1200.0f;

	/** Rear taillight attenuation radius in cm. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights")
	float VehicleTaillightAttenuationRadiusCm = 420.0f;

	/** Subtle Noir red color for rear taillights. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|VehicleLights")
	FLinearColor VehicleTaillightColor = FLinearColor(1.0f, 0.08f, 0.04f, 1.0f);

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Components")
	TObjectPtr<USceneComponent> SceneRoot = nullptr;

	/** Dedicated non-atmosphere DirectionalLight for cool silvery winter moonlight at night. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Components")
	TObjectPtr<UDirectionalLightComponent> MoonLightComponent = nullptr;

	UPROPERTY(Transient)
	TArray<TObjectPtr<USpotLightComponent>> LampLightPool;

	UPROPERTY(Transient)
	TArray<FSektorCVehicleLightRig> VehicleLightRigs;

private:
	void DiscoverSceneActors();
	void EnsureMPC();
	void LoadLampPositionsIfEmpty();
	void InitializeLampLightPool();
	void UpdateSunAndMoonLighting();
	void UpdateAtmosphereAndFog();
	void UpdateMPCParameters();
	void UpdateLampLightPool();
	void DiscoverAndAttachVehicleLights();
	void UpdateVehicleLights();
	void HandleDebugInput();
	void ShowTimeFeedback(const FString& Prefix, FColor Color) const;

	static float ComputeLampTurnOnOffset(const FVector& Pos);
	void ResetCalendarToStart();
	void UpdateCalendarFields();

	int32 SpeedPresetIndex = 0;
	int32 TimePresetIndex = 2; // Start near afternoon so first F7 jumps cleanly
	float LampPoolUpdateAccum = 0.0f;
	float VehicleScanAccum = 0.0f;
};
