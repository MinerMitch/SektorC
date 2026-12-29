#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCTrafficLane.generated.h"

class USplineComponent;

UCLASS(Blueprintable)
class SEKTORC_API ASektorCTrafficLane : public AActor
{
	GENERATED_BODY()

public:
	ASektorCTrafficLane();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Traffic")
	TObjectPtr<USplineComponent> LaneSpline;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	FString LaneName = TEXT("Lane_Default");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic", meta = (ClampMin = "200.0", ClampMax = "3500.0"))
	float SpeedLimitCmS = 1100.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	bool bClosedLoop = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	float LaneWidthCm = 350.0f;

	UFUNCTION(BlueprintCallable, Category = "AAA Traffic")
	float GetSplineLength() const;

	UFUNCTION(BlueprintCallable, Category = "AAA Traffic")
	void GetTransformAtDistance(float Distance, FVector& OutLocation, FRotator& OutRotation) const;
};
