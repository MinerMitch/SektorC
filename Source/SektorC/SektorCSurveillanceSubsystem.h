#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "SektorCSurveillanceSubsystem.generated.h"

class ASektorCSurveillanceCamera;
class ASektorCInformantNPC;
class ASektorCFalseTrail;

UENUM(BlueprintType)
enum class ESektorCSuspicionLevel : uint8
{
	Unauffaellig   UMETA(DisplayName = "Unauffaellig"),
	Verdacht       UMETA(DisplayName = "Stufe 1 - Verdacht"),
	Bezirk         UMETA(DisplayName = "Stufe 2 - Bezirksfahndung"),
	Geheimdienst   UMETA(DisplayName = "Stufe 3 - Geheimdienst"),
	Abriegelung    UMETA(DisplayName = "Stufe 4 - Abriegelung")
};

UCLASS()
class SEKTORC_API USektorCSurveillanceSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	// --- Kaestner Suspicion Meter (0..100) ---
	UFUNCTION(BlueprintCallable, Category = "SektorC|Surveillance")
	void AddSuspicion(float Delta, const FString& SourceReason, FVector AlertLocation = FVector::ZeroVector);

	UFUNCTION(BlueprintCallable, Category = "SektorC|Surveillance")
	void ReduceSuspicion(float Amount, const FString& Reason);

	UFUNCTION(BlueprintPure, Category = "SektorC|Surveillance")
	float GetKaestnerSuspicion() const { return KaestnerSuspicion; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Surveillance")
	ESektorCSuspicionLevel GetSuspicionLevel() const;

	UFUNCTION(BlueprintPure, Category = "SektorC|Surveillance")
	FString GetSuspicionLevelLabel() const;

	// --- Camila Shadow Protocol & Camera/Social Score ---
	UFUNCTION(BlueprintCallable, Category = "SektorC|ShadowProtocol")
	void ToggleShadowProtocolOverlay();

	UFUNCTION(BlueprintPure, Category = "SektorC|ShadowProtocol")
	bool IsShadowProtocolOverlayActive() const { return bShadowProtocolOverlayActive; }

	/** Trigger Camila's Shadow Protocol intervention: hacks focused/nearest camera, or washes Social Score if no camera is targeted. */
	UFUNCTION(BlueprintCallable, Category = "SektorC|ShadowProtocol")
	bool TriggerShadowProtocolHack(APlayerController* PC);

	UFUNCTION(BlueprintCallable, Category = "SektorC|ShadowProtocol")
	void AddCameraScore(int32 Points, const FString& Reason);

	UFUNCTION(BlueprintCallable, Category = "SektorC|ShadowProtocol")
	void ModifySocialScore(float Delta);

	UFUNCTION(BlueprintPure, Category = "SektorC|ShadowProtocol")
	int32 GetCamilaCameraScore() const { return CamilaCameraScore; }

	UFUNCTION(BlueprintPure, Category = "SektorC|ShadowProtocol")
	float GetSocialScore() const { return SocialScore; }

	UFUNCTION(BlueprintPure, Category = "SektorC|ShadowProtocol")
	bool IsSocialScoreWashed() const { return SocialScoreWashTimeRemaining > 0.f; }

	UFUNCTION(BlueprintPure, Category = "SektorC|ShadowProtocol")
	float GetSocialScoreWashTimeRemaining() const { return SocialScoreWashTimeRemaining; }

	UFUNCTION(BlueprintPure, Category = "SektorC|ShadowProtocol")
	float GetShadowProtocolCooldown() const { return ShadowProtocolCooldown; }

	UFUNCTION(BlueprintPure, Category = "SektorC|ShadowProtocol")
	float GetShadowProtocolHeat() const { return ShadowProtocolUsageHeat; }

	/** Computes player's current stealth exposure multiplier (climbing/sprinting/vehicle increases visibility, washed Social Score decreases it). */
	float GetPlayerSuspicionMultiplier(APawn* PlayerPawn) const;

	// --- False Trails ---
	UFUNCTION(BlueprintCallable, Category = "SektorC|Informants")
	ASektorCFalseTrail* DeployFalseTrail(APlayerController* PC);

	UFUNCTION(BlueprintPure, Category = "SektorC|Informants")
	float GetFalseTrailCooldown() const { return FalseTrailCooldown; }

	// --- Directional Microphone (Seebenisch) ---
	void SetDirectionalMicActive(bool bActive);
	void UpdateDirectionalMic(APlayerController* PC, float DeltaTime);

	UFUNCTION(BlueprintPure, Category = "SektorC|Informants")
	bool IsDirectionalMicActive() const { return bDirectionalMicActive; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Informants")
	float GetMicSignalStrength() const { return MicSignalStrength; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Informants")
	float GetMicScanProgress() const { return MicScanProgress; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Informants")
	FString GetMicSubtitle() const { return MicInterceptedSubtitle; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Informants")
	FString GetMicTargetLabel() const { return MicTargetRoleLabel; }

	// --- Alerts & Stats for HUD ---
	void PushHudAlert(const FString& Message, const FLinearColor& Color, float Duration = 4.5f);

	FString GetLatestAlertMessage() const { return LatestAlertTimeRemaining > 0.f ? LatestAlertMessage : FString(); }
	FLinearColor GetLatestAlertColor() const { return LatestAlertColor; }

	void RegisterCamera(ASektorCSurveillanceCamera* Cam);
	void UnregisterCamera(ASektorCSurveillanceCamera* Cam);
	void RegisterInformant(ASektorCInformantNPC* Informant);
	void UnregisterInformant(ASektorCInformantNPC* Informant);
	void NotifyInformantExposed(ASektorCInformantNPC* Informant);
	void NotifyCameraAlerting();

	int32 GetTotalCameraCount() const { return RegisteredCameras.Num(); }
	int32 GetHackedCameraCount() const;
	int32 GetExposedInformantCount() const { return ExposedInformantCount; }
	int32 GetTotalHostileInformantCount() const;

	// Designer-tunable defaults
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Config")
	float SuspicionDecayPerSecond = 2.2f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Config")
	float ShadowProtocolHackCooldownSec = 8.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Config")
	float CameraHackDurationSec = 22.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Config")
	float SocialScoreWashDurationSec = 600.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Config")
	float FalseTrailCooldownSec = 10.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Config")
	float DirectionalMicRange = 3500.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Config")
	float DirectionalMicHalfAngleDeg = 18.f;

private:
	float KaestnerSuspicion = 0.f;
	float SocialScore = 78.f;
	int32 CamilaCameraScore = 0;

	bool bShadowProtocolOverlayActive = false;
	float ShadowProtocolCooldown = 0.f;
	float ShadowProtocolUsageHeat = 0.f;
	float SocialScoreWashTimeRemaining = 0.f;
	float FalseTrailCooldown = 0.f;

	double LastAlertInputTime = -10.0;

	// Directional Mic state
	bool bDirectionalMicActive = false;
	TWeakObjectPtr<ASektorCInformantNPC> MicTargetActor;
	float MicSignalStrength = 0.f;
	float MicScanProgress = 0.f;
	FString MicInterceptedSubtitle;
	FString MicTargetRoleLabel;

	// HUD banner
	FString LatestAlertMessage;
	FLinearColor LatestAlertColor = FLinearColor(0.95f, 0.72f, 0.18f, 1.f);
	float LatestAlertTimeRemaining = 0.f;

	// Registries
	TArray<TWeakObjectPtr<ASektorCSurveillanceCamera>> RegisteredCameras;
	TArray<TWeakObjectPtr<ASektorCInformantNPC>> RegisteredInformants;
	int32 ExposedInformantCount = 0;
};
