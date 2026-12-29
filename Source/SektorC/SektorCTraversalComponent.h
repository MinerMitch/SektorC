#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SektorCTraversalComponent.generated.h"

class ACharacter;
class UCharacterMovementComponent;
class APlayerController;

UENUM(BlueprintType)
enum class ESektorCClimbMode : uint8
{
	None         UMETA(DisplayName = "None"),
	Downspout    UMETA(DisplayName = "Downspout"),
	FacadeWindow UMETA(DisplayName = "FacadeWindow"),
	Mantling     UMETA(DisplayName = "Mantling")
};

UENUM(BlueprintType)
enum class ESektorCSwimState : uint8
{
	None         UMETA(DisplayName = "None"),
	Surface      UMETA(DisplayName = "Surface"),
	Underwater   UMETA(DisplayName = "Underwater"),
	ExitingWater UMETA(DisplayName = "ExitingWater")
};

struct FSektorCDownspout
{
	FVector2D XY = FVector2D::ZeroVector;
	float ZBot = 0.f;
	float ZTop = 0.f;
	FVector2D OutNormal = FVector2D(1.f, 0.f);
};

UCLASS(ClassGroup = (SektorC), meta = (BlueprintSpawnableComponent))
class SEKTORC_API USektorCTraversalComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	USektorCTraversalComponent();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Called on F press: grab nearby downspout or window/facade */
	void OnGrabPressed();

	/** Called on SpaceBar press: grab if airborne/near downspout, mantle/wall-jump if climbing, surface/shore-exit if swimming */
	void OnSpacePressed();

	/** Called on C or LeftControl press: release climb or dive underwater */
	void OnReleaseOrDivePressed();

	/** Cleanly exits climbing/swimming (e.g. when entering a vehicle) */
	void ForceExitTraversal();

	UFUNCTION(BlueprintPure, Category = "SektorC|Traversal")
	ESektorCClimbMode GetClimbMode() const { return ClimbMode; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Traversal")
	ESektorCSwimState GetSwimState() const { return SwimState; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Traversal")
	bool IsClimbing() const { return ClimbMode != ESektorCClimbMode::None; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Traversal")
	bool IsSwimming() const { return SwimState != ESektorCSwimState::None; }

	/** Returns localized German HUD context hint (empty if none) */
	FString GetHUDHintText() const;

	/** Returns number of loaded Chemnitz downspouts (for diagnostics/verification) */
	UFUNCTION(BlueprintPure, Category = "SektorC|Traversal")
	static int32 GetLoadedDownspoutCount();

protected:
	// --- Climbing parameters ---
	UPROPERTY(EditDefaultsOnly, Category = "Climbing")
	float DownspoutDetectRadius = 120.f;

	UPROPERTY(EditDefaultsOnly, Category = "Climbing")
	float FacadeDetectDistance = 115.f;

	UPROPERTY(EditDefaultsOnly, Category = "Climbing")
	float DownspoutClimbSpeed = 240.f;

	UPROPERTY(EditDefaultsOnly, Category = "Climbing")
	float DownspoutFastSpeed = 340.f;

	UPROPERTY(EditDefaultsOnly, Category = "Climbing")
	float FacadeClimbSpeed = 175.f;

	UPROPERTY(EditDefaultsOnly, Category = "Climbing")
	float FacadeFastSpeed = 255.f;

	UPROPERTY(EditDefaultsOnly, Category = "Climbing")
	float WallOffsetFromSurface = 44.f;

	UPROPERTY(EditDefaultsOnly, Category = "Climbing")
	float MantleDuration = 0.36f;

	// --- Swimming parameters ---
	UPROPERTY(EditDefaultsOnly, Category = "Swimming")
	float SwimSpeed = 260.f;

	UPROPERTY(EditDefaultsOnly, Category = "Swimming")
	float SwimFastSpeed = 420.f;

	UPROPERTY(EditDefaultsOnly, Category = "Swimming")
	float UnderwaterAscendSpeed = 240.f;

	UPROPERTY(EditDefaultsOnly, Category = "Swimming")
	float UnderwaterDiveSpeed = 220.f;

	UPROPERTY(EditDefaultsOnly, Category = "Swimming")
	float DefaultWaterSurfaceZ = 307.27f;

	UPROPERTY(EditDefaultsOnly, Category = "Swimming")
	float SurfaceFloatOffsetZ = 38.f;

private:
	static void EnsureDownspoutsLoaded();
	static TArray<FSektorCDownspout> Downspouts;
	static bool bDownspoutsLoaded;

	void CacheWaterVolumes();
	bool QueryWaterAtLocation(const FVector& Loc, float& OutWaterSurfaceZ) const;

	// Candidate detection
	bool FindNearestDownspout(const FVector& Loc, const FVector& Forward, float MaxRadius, int32& OutIndex) const;
	bool TraceFacade(const FVector& Origin, const FVector& Direction, float Distance, FHitResult& OutHit) const;
	bool CheckCanMantle(const FVector& WallNormal, FVector& OutMantleTarget) const;

	// Climb transitions & updates
	void EnterDownspoutClimb(int32 DownspoutIdx);
	void EnterFacadeClimb(const FHitResult& WallHit);
	void StartMantle(const FVector& TargetLocation, bool bFromWater);
	void StopClimbing(bool bWallJumpBack = false);

	void TickClimbDetection();
	void TickDownspoutClimb(float DeltaTime, APlayerController* PC);
	void TickFacadeClimb(float DeltaTime, APlayerController* PC);
	void TickMantling(float DeltaTime);

	// Swim transitions & updates
	void UpdateWaterDetection(float DeltaTime);
	void EnterWater(float WaterSurfaceZ);
	void ExitWaterToWalking();
	void TickSwimming(float DeltaTime, APlayerController* PC);
	bool TryWaterShoreMantle(APlayerController* PC);

	// Input suppression & procedural visual feedback
	void SetMoveInputSuppressed(bool bSuppress);
	void UpdateProceduralVisuals(float DeltaTime, float SpeedRatio, bool bIsSwim);
	void ResetProceduralVisuals();

	TWeakObjectPtr<ACharacter> OwnerChar;
	TWeakObjectPtr<UCharacterMovementComponent> MoveComp;

	ESektorCClimbMode ClimbMode = ESektorCClimbMode::None;
	ESektorCSwimState SwimState = ESektorCSwimState::None;

	// Detection flags for HUD
	bool bCanGrabDownspout = false;
	bool bCanGrabFacade = false;
	int32 CandidateDownspoutIdx = INDEX_NONE;
	FHitResult CandidateFacadeHit;

	// Active climb state
	int32 ActiveDownspoutIdx = INDEX_NONE;
	FVector ActiveWallNormal = FVector::ForwardVector;
	FVector ActiveWallPoint = FVector::ZeroVector;
	double LastClimbReleaseTime = -10.0;

	// Mantle / Water-Exit interpolation
	FVector MantleStartLoc = FVector::ZeroVector;
	FVector MantleTargetLoc = FVector::ZeroVector;
	float MantleElapsed = 0.f;
	bool bMantleFromWater = false;

	// Active water state
	float ActiveWaterSurfaceZ = 307.27f;
	float SwimTime = 0.f;
	TArray<FBox> CachedWaterBoxes;

	// Procedural mesh animation state
	bool bSavedMeshRelTransform = false;
	FVector SavedMeshRelLoc = FVector::ZeroVector;
	FRotator SavedMeshRelRot = FRotator::ZeroRotator;
	float ClimbAnimPhase = 0.f;

	// Saved CMC settings
	bool bSavedOrientRotToMove = true;
	bool bMoveInputIgnored = false;
};
