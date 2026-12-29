#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCFalseTrail.generated.h"

class UStaticMeshComponent;
class USceneComponent;

UCLASS(Blueprintable)
class SEKTORC_API ASektorCFalseTrail : public AActor
{
	GENERATED_BODY()

public:
	ASektorCFalseTrail();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

	/** Pulses the decoy signal and lures hostile informants within LureRadius. Returns number of lured NPCs. */
	UFUNCTION(BlueprintCallable, Category = "SektorC|Informant")
	int32 TriggerLurePulse();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|FalseTrail")
	float LureRadius = 3500.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|FalseTrail")
	float LifeTimeSeconds = 24.0f;

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USceneComponent> RootComp;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> TransponderBoxMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> BeaconMesh;

private:
	float ElapsedTime = 0.f;
	float NextPulseTime = 3.0f;
};
