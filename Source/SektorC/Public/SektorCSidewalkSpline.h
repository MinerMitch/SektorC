#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCSidewalkSpline.generated.h"

class USplineComponent;

UCLASS(Blueprintable)
class SEKTORC_API ASektorCSidewalkSpline : public AActor
{
	GENERATED_BODY()

public:
	ASektorCSidewalkSpline();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Crowd")
	TObjectPtr<USplineComponent> SidewalkSpline;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	FString SidewalkName = TEXT("Sidewalk_Default");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	bool bClosedLoop = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	float SidewalkHalfWidthCm = 45.0f;

	UFUNCTION(BlueprintCallable, Category = "AAA Crowd")
	float GetSplineLength() const;
};
