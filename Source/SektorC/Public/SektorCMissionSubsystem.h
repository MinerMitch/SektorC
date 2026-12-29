#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "SektorCMissionSubsystem.generated.h"

class APlayerController;
class APawn;
class ASektorCMissionObjectiveActor;
class AWheeledVehiclePawn;

USTRUCT(BlueprintType)
struct SEKTORC_API FSektorCMissionObjective
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	FName Id;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	FText Title;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	FText Description;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	FVector TargetLocation = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	float TriggerRadius = 280.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	bool bRequireInteract = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	bool bCompleted = false;
};

USTRUCT(BlueprintType)
struct SEKTORC_API FSektorCMission
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	FName Id;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	FText Title;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	FName SectorName;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	TArray<FSektorCMissionObjective> Objectives;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	bool bActive = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	bool bCompleted = false;
};

USTRUCT(BlueprintType)
struct SEKTORC_API FSektorCSectorProgress
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	FName SectorName;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	float ControlPercent = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	int32 CompletedMissions = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	int32 TotalMissions = 0;
};

/**
 * Lightweight The-Saboteur-style sector / mission runtime.
 * Starts the playable Schlossberg recon mission in Game/PIE worlds.
 */
UCLASS()
class SEKTORC_API USektorCMissionSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	UFUNCTION(BlueprintCallable, Category = "SektorC|Mission")
	void StartMission();

	UFUNCTION(BlueprintCallable, Category = "SektorC|Mission")
	void CompleteCurrentObjective();

	UFUNCTION(BlueprintCallable, Category = "SektorC|Mission")
	void AdvanceObjective();

	UFUNCTION(BlueprintPure, Category = "SektorC|Mission")
	FSektorCMission GetActiveMission() const { return ActiveMission; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Mission")
	FSektorCMissionObjective GetCurrentObjective() const;

	UFUNCTION(BlueprintPure, Category = "SektorC|Mission")
	FSektorCSectorProgress GetSectorProgress(FName SectorName) const;

	UFUNCTION(BlueprintCallable, Category = "SektorC|Mission")
	void NotifyPlayerEnteredVehicle();

	UFUNCTION(BlueprintCallable, Category = "SektorC|Mission")
	void NotifyObjectiveInteracted(FName ObjectiveId);

	/** Called from the player controller once a pawn exists (Game/PIE only). */
	void EnsureStartMissionForPlayer(APlayerController* PC);

	UFUNCTION(BlueprintPure, Category = "SektorC|Mission")
	bool HasActiveMission() const { return ActiveMission.bActive && !ActiveMission.bCompleted; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Mission")
	bool HasCurrentObjective() const;

	UFUNCTION(BlueprintPure, Category = "SektorC|Mission")
	FVector GetCurrentObjectiveWorldLocation() const;

	UFUNCTION(BlueprintPure, Category = "SektorC|Mission")
	FString GetHudToastMessage() const { return HudToastMessage; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Mission")
	bool HasHudToast() const { return HudToastRemaining > 0.f && !HudToastMessage.IsEmpty(); }

	ASektorCMissionObjectiveActor* GetActiveObjectiveActor() const { return ActiveObjectiveActor.Get(); }

private:
	void TryStartDefaultMission();
	void BuildSchlossbergStartMission();
	void RefreshObjectiveRuntime();
	void UpdateVehicleObjectiveTarget();
	void TryCompleteApproachObjectives();
	void SpawnRadioObjectiveIfNeeded();
	bool FindSafeRadioSpawnLocation(const FVector& SpawnOrigin, FVector& OutLocation) const;
	bool IsOnRoadway(const FVector& Location) const;
	bool TraceGround(const FVector& XYOrigin, float ProbeZ, FVector& OutGround) const;
	AWheeledVehiclePawn* FindNearestPlayerVehicle(const FVector& FromLocation) const;
	APawn* GetPlayerPawn() const;
	void PushHudToast(const FString& Message, float Duration = 4.0f);
	void ApplySectorProgressAfterMission();
	int32 FindCurrentObjectiveIndex() const;

	UPROPERTY()
	FSektorCMission ActiveMission;

	UPROPERTY()
	TMap<FName, FSektorCSectorProgress> SectorProgress;

	UPROPERTY()
	TWeakObjectPtr<ASektorCMissionObjectiveActor> ActiveObjectiveActor;

	UPROPERTY()
	TWeakObjectPtr<APlayerController> CachedPlayerController;

	bool bDefaultMissionStarted = false;
	bool bRadioSpawnAttempted = false;
	bool bHasCachedSpawnOrigin = false;
	FVector CachedSpawnOrigin = FVector::ZeroVector;
	float HudToastRemaining = 0.f;
	FString HudToastMessage;
};
