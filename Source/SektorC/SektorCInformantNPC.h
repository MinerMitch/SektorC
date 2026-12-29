#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCInformantNPC.generated.h"

class UStaticMeshComponent;
class USceneComponent;
class UMaterialInstanceDynamic;

UENUM(BlueprintType)
enum class ESektorCInformantRole : uint8
{
	Blockwart  UMETA(DisplayName = "Blockwart (Stationaer)"),
	Spitzel    UMETA(DisplayName = "Spitzel (Zivil / Patrouille)"),
	Civilian   UMETA(DisplayName = "Harmloser Nachbar")
};

UENUM(BlueprintType)
enum class ESektorCInformantState : uint8
{
	IdleOrPatrol     UMETA(DisplayName = "Beobachtend / Patrouille"),
	Suspicious       UMETA(DisplayName = "Misstrauisch"),
	ReportingToBoss  UMETA(DisplayName = "Funkt an Dr. Kaestner"),
	DistractedByTrail UMETA(DisplayName = "Folgt falscher Faehrte")
};

UCLASS(Blueprintable)
class SEKTORC_API ASektorCInformantNPC : public AActor
{
	GENERATED_BODY()

public:
	ASektorCInformantNPC();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaTime) override;

	UFUNCTION(BlueprintPure, Category = "SektorC|Informant")
	bool IsHostileRole() const { return InformantRole != ESektorCInformantRole::Civilian; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Informant")
	bool IsExposed() const { return bIsExposed; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Informant")
	FString GetRoleDisplayName() const;

	UFUNCTION(BlueprintPure, Category = "SektorC|Informant")
	FString GetCodename() const { return Codename; }

	/** Advances directional microphone scan (Seebenisch). Returns normalized progress 0..1. */
	float AdvanceDirectionalMicScan(float DeltaTime, float SignalStrength);

	FString GetInterceptedChatter() const;
	FString GetMicStatusLabel() const;

	/** Lures this NPC toward a false trail, cancelling any active radio report. Returns true if affected. */
	UFUNCTION(BlueprintCallable, Category = "SektorC|Informant")
	void SetInformantRoleIndex(int32 RoleIndex);

	UFUNCTION(BlueprintCallable, Category = "SektorC|Informant")
	bool LureToFalseTrail(const FVector& TrailLocation, float DurationSeconds = 18.0f);

	// Designer-tunable properties
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Informant")
	ESektorCInformantRole InformantRole = ESektorCInformantRole::Spitzel;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Informant")
	FString Codename = TEXT("Posten Schloßberg");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Informant")
	FString CustomInterceptedLine;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Informant")
	bool bPatrols = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Informant")
	FVector PatrolOffset = FVector(650.f, 0.f, 0.f);

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Informant")
	float PatrolSpeed = 165.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Informant")
	float VisionRange = 2000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Informant")
	float VisionHalfAngleDeg = 55.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Informant")
	float HearingRange = 900.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Informant")
	float ReportSuspicionPenalty = 18.0f;

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USceneComponent> RootComp;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> LegsMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> CoatTorsoMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> HeadMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> HatBrimMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> StatusMarkerMesh;

private:
	void ApplyRoleVisuals();
	void UpdateStatusMarker(float DeltaTime);
	void MoveTowardsGroundPoint(const FVector& TargetXY, float Speed, float DeltaTime);
	void TickObservation(float DeltaTime, APawn* PlayerPawn);

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> CoatMatDyn;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> MarkerMatDyn;

	FVector HomeLocation = FVector::ZeroVector;
	FVector PatrolEndLocation = FVector::ZeroVector;
	bool bHeadingToPatrolEnd = true;
	float PatrolPauseTimer = 0.f;

	ESektorCInformantState CurrentState = ESektorCInformantState::IdleOrPatrol;
	float LocalSuspicion = 0.f;
	float ReportCountdown = 0.f;
	float ReportCooldown = 0.f;

	// False trail distraction
	FVector DistractionTarget = FVector::ZeroVector;
	float DistractionTimeRemaining = 0.f;

	// Directional mic scanning
	float MicScanAccum = 0.f;
	bool bIsExposed = false;
	bool bIsVerifiedCivilian = false;
	float VisualPulseTime = 0.f;
};
