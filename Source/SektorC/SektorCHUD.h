#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "SektorCHUD.generated.h"

class USektorCSurveillanceSubsystem;
class UTexture2D;
class ASektorCDayNightManager;

UCLASS()
class SEKTORC_API ASektorCHUD : public AHUD
{
	GENERATED_BODY()

public:
	ASektorCHUD();

	virtual void DrawHUD() override;

private:
	void DrawSurveillancePanels(USektorCSurveillanceSubsystem* Sub, UFont* Font, UFont* SmallFont);
	void DrawMinimap(USektorCSurveillanceSubsystem* Sub, UFont* Font, UFont* SmallFont);
	void DrawClockBar(float X, float Y, float BarW, float BarH, const FLinearColor& FrameCol, UFont* Font, UFont* SmallFont);
	void DrawVehicleSpeedometer(UFont* LargeFont, UFont* Font, UFont* SmallFont, bool bStoryOn);
	void DrawMissionPanel(UFont* Font, UFont* SmallFont, bool bStoryOn);
	void DrawInteractionPrompt(UFont* Font, UFont* SmallFont);
	void DrawTeleportHint(UFont* Font);
	ASektorCDayNightManager* GetDayNightManager();

	/** Cached day/night manager (lazy TActorIterator lookup, retried at most once per second). */
	TWeakObjectPtr<ASektorCDayNightManager> CachedDayNightManager;
	float NextDayNightLookupTime = 0.f;

	/** 4096x8192 isotropic GTA Minimap texture (/Game/SektorC/UI/T_Minimap_Chemnitz_Leipzig), mapped to X=[-1035000, +245000] cm, Y=[-2240000, +320000] cm (3.125 m/px). */
	UPROPERTY(Transient)
	TObjectPtr<UTexture2D> MinimapTexture = nullptr;

	/** Smoothly interpolated world half-extent (cm) displayed on the minimap (12000 cm on foot, up to 22000 cm in vehicle). */
	float CurrentMinimapRadiusCm = 12000.f;

	/** Smoothly damped vehicle speed (km/h) for jitter-free Tesla-style speedometer readout. */
	float DisplayedSpeedKmh = 0.f;

	/** Avoid repeated LoadObject calls if the texture asset is unavailable. */
	bool bTriedLazyLoadMinimap = false;
};
