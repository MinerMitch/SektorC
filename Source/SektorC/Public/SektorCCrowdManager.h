#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCCrowdManager.generated.h"

class ASektorCSidewalkSpline;
class ASektorCPedestrian;

UCLASS(Blueprintable)
class SEKTORC_API ASektorCCrowdManager : public AActor
{
	GENERATED_BODY()

public:
	ASektorCCrowdManager();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	float NearLODDistanceCm = 8000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	float MidLODDistanceCm = 20000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	float PlayerYieldRadiusCm = 145.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Crowd")
	TArray<TObjectPtr<ASektorCSidewalkSpline>> ManagedSidewalks;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Crowd")
	TArray<TObjectPtr<ASektorCPedestrian>> ManagedPedestrians;

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

private:
	FVector GetViewerLocation(FVector& OutPlayerPawnLoc, bool& bOutHasPlayerPawn) const;
	float MidAccum = 0.0f;
	float FarAccum = 0.0f;
};
