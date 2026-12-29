#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCPedestrian.generated.h"

class USkeletalMeshComponent;
class UAnimSequence;
class ASektorCSidewalkSpline;

UCLASS(Blueprintable)
class SEKTORC_API ASektorCPedestrian : public AActor
{
	GENERATED_BODY()

public:
	ASektorCPedestrian();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Crowd")
	TObjectPtr<USceneComponent> RootComp;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Crowd")
	TObjectPtr<USkeletalMeshComponent> BaseMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Crowd")
	TObjectPtr<USkeletalMeshComponent> BodyMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Crowd")
	TObjectPtr<USkeletalMeshComponent> TopMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Crowd")
	TObjectPtr<USkeletalMeshComponent> BottomMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Crowd")
	TObjectPtr<USkeletalMeshComponent> ShoesMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Crowd")
	TObjectPtr<USkeletalMeshComponent> FaceMesh;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	TObjectPtr<ASektorCSidewalkSpline> AssignedSidewalk = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	float DistanceAlongSidewalk = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	int32 WalkDirection = 1;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	float LateralOffsetCm = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd", meta = (ClampMin = "80.0", ClampMax = "200.0"))
	float WalkSpeedCmS = 130.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd", meta = (ClampMin = "0.75", ClampMax = "1.25"))
	float AnimPlayRate = 1.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	float StartAnimOffsetSec = 0.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	TObjectPtr<UAnimSequence> WalkAnim = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Crowd")
	TObjectPtr<UAnimSequence> IdleAnim = nullptr;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Crowd")
	bool bIsIdle = false;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Crowd")
	float TotalDistanceWalkedCm = 0.0f;

	UFUNCTION(BlueprintCallable, Category = "AAA Crowd")
	void ApplyModularSetup();

	void SnapToSidewalkImmediate();
	void StepPedestrian(float DeltaTime, float DistToViewer, bool bShouldYield, bool bNearLOD);

protected:
	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;

private:
	void SetAnimationState(bool bIdle);
	void UpdateLODByDistance(float DistToViewer);

	float SmoothedGroundZ = 0.0f;
	bool bHasSmoothedZ = false;
	int32 CurrentForcedLOD = -1;
	bool bAnimInitialized = false;
};
