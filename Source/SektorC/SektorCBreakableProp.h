// Sektor C - Chemnitz Open World (UE 5.9)
// GTA-style breakable street prop (traffic lights & street signs).
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCBreakableProp.generated.h"

class UStaticMeshComponent;

UCLASS(Blueprintable, BlueprintType)
class SEKTORC_API ASektorCBreakableProp : public AActor
{
	GENERATED_BODY()

public:
	ASektorCBreakableProp();

	/** Root static mesh (Movable, SimulatePhysics=false until struck). */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "GTA Breakable")
	TObjectPtr<UStaticMeshComponent> PropMesh;

	/** Minimum impact speed (cm/s) to knock the prop down (~250 cm/s = 9 km/h). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "GTA Breakable")
	float BreakSpeedThresholdCmPerSec = 250.0f;

	/** Multiplier on incoming vehicle velocity for linear knockdown impulse. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "GTA Breakable")
	float KnockdownImpulseScale = 1.35f;

	/** Upward pop velocity change (cm/s) so the pole lifts cleanly off its base. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "GTA Breakable")
	float UpwardPopImpulse = 180.0f;

	/** Angular spin impulse (deg/s) so the pole pitches forward & tumbles like in GTA. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "GTA Breakable")
	float AngularSpinImpulse = 380.0f;

	/** Effective physics mass in kg (~18 kg signs, ~32-55 kg standard/kombi lights, ~95 kg cantilever lights). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "GTA Breakable")
	float PropMassKg = 18.0f;

	/** Briefly ignore ECC_Vehicle after impact so the car plows cleanly through without snagging. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "GTA Breakable")
	bool bDisableVehicleCollisionBrieflyAfterBreak = true;

	/** Duration (seconds) to ignore ECC_Vehicle right after knockdown. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "GTA Breakable", meta = (EditCondition = "bDisableVehicleCollisionBrieflyAfterBreak"))
	float VehicleIgnoreDurationSeconds = 0.18f;

	/** Seconds after knockdown before checking whether to put the rigid body to sleep. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "GTA Breakable")
	float SleepCheckDelaySeconds = 6.0f;

	/** Optional auto-reset timer in seconds (0 = stay knocked down like GTA). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "GTA Breakable")
	float AutoResetAfterSeconds = 0.0f;

	/** True once this prop has been knocked down. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "GTA Breakable")
	bool bIsKnockedDown = false;

	/** Manually trigger knockdown (e.g. from Blueprints, explosions, or vehicles). */
	UFUNCTION(BlueprintCallable, Category = "GTA Breakable")
	void TriggerKnockdown(FVector HitLocation, FVector ImpactVelocity);

	/** Restore prop to its original upright static state. */
	UFUNCTION(BlueprintCallable, Category = "GTA Breakable")
	void ResetProp();

protected:
	virtual void BeginPlay() override;

	UFUNCTION()
	void OnPropHit(
		UPrimitiveComponent* HitComp,
		AActor* OtherActor,
		UPrimitiveComponent* OtherComp,
		FVector NormalImpulse,
		const FHitResult& Hit);

private:
	void RestoreVehicleCollision();
	void TryPutToSleep();

	FTransform InitialTransform;
	FTimerHandle VehicleCollisionTimerHandle;
	FTimerHandle SleepTimerHandle;
	FTimerHandle ResetTimerHandle;
	int32 SleepRetryCount = 0;
};
