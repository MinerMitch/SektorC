#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCTrafficVehicle.generated.h"

class UStaticMeshComponent;
class ASektorCTrafficLane;

UCLASS(Blueprintable)
class SEKTORC_API ASektorCTrafficVehicle : public AActor
{
	GENERATED_BODY()

public:
	ASektorCTrafficVehicle();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Traffic")
	TObjectPtr<USceneComponent> RootComp;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Traffic")
	TObjectPtr<UStaticMeshComponent> VehicleMesh;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	TObjectPtr<ASektorCTrafficLane> AssignedLane = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	float DistanceAlongLane = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic", meta = (ClampMin = "200.0", ClampMax = "3000.0"))
	float CruiseSpeedCmS = 1050.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Traffic")
	float CurrentSpeedCmS = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	float MaxAccelerationCmS2 = 420.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	float MaxBrakingCmS2 = 950.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	float VehicleHalfLengthCm = 240.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	float MinHeadwayGapCm = 420.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	float BrakeStartGapCm = 1500.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	float GroundZOffsetCm = 0.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Traffic")
	bool bIsBraking = false;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Traffic")
	float TotalDistanceTraveledCm = 0.0f;

	void SnapToLaneImmediate();
	void StepVehicle(float DeltaTime, float AheadGapCm, bool bNearLOD, const TArray<AActor*>& TraceIgnoreActors);

private:
	float SmoothedGroundZ = 0.0f;
	float SmoothedPitch = 0.0f;
	bool bHasSmoothedInit = false;
	float ObstacleCheckAccum = 0.0f;
	float CachedObstacleGapCm = 99999.0f;
};
