#include "SektorCTrafficVehicle.h"
#include "SektorCTrafficLane.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SplineComponent.h"
#include "Engine/World.h"

ASektorCTrafficVehicle::ASektorCTrafficVehicle()
{
	PrimaryActorTick.bCanEverTick = false;

	RootComp = CreateDefaultSubobject<USceneComponent>(TEXT("RootComp"));
	SetRootComponent(RootComp);
	RootComp->SetMobility(EComponentMobility::Movable);

	VehicleMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("VehicleMesh"));
	VehicleMesh->SetupAttachment(RootComp);
	VehicleMesh->SetMobility(EComponentMobility::Movable);
	VehicleMesh->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	VehicleMesh->SetGenerateOverlapEvents(false);
	VehicleMesh->SetCastShadow(true);
}

void ASektorCTrafficVehicle::SnapToLaneImmediate()
{
	if (!AssignedLane || !AssignedLane->LaneSpline)
	{
		return;
	}
	FVector Loc;
	FRotator Rot;
	AssignedLane->GetTransformAtDistance(DistanceAlongLane, Loc, Rot);
	Loc.Z += GroundZOffsetCm;
	SmoothedGroundZ = Loc.Z;
	SmoothedPitch = FMath::Clamp(Rot.Pitch, -12.0f, 12.0f);
	bHasSmoothedInit = true;
	SetActorLocationAndRotation(Loc, FRotator(SmoothedPitch, Rot.Yaw, 0.0f), false, nullptr, ETeleportType::TeleportPhysics);
}

void ASektorCTrafficVehicle::StepVehicle(float DeltaTime, float AheadGapCm, bool bNearLOD, const TArray<AActor*>& TraceIgnoreActors)
{
	if (!AssignedLane || !AssignedLane->LaneSpline || DeltaTime <= KINDA_SMALL_NUMBER)
	{
		return;
	}

	UWorld* World = GetWorld();
	const float LaneLen = AssignedLane->GetSplineLength();
	if (LaneLen < 100.0f)
	{
		return;
	}

	// 1. Forward obstacle check (player pawn / player vehicle / cross traffic) at 10 Hz in Near LOD
	float EffectiveGap = AheadGapCm;
	if (bNearLOD && World)
	{
		ObstacleCheckAccum += DeltaTime;
		if (ObstacleCheckAccum >= 0.1f)
		{
			ObstacleCheckAccum = 0.0f;
			CachedObstacleGapCm = 99999.0f;

			const FVector Fwd = GetActorForwardVector();
			const FVector Start = GetActorLocation() + FVector(0.0f, 0.0f, 95.0f) + Fwd * (VehicleHalfLengthCm + 30.0f);
			const FVector End = Start + Fwd * 950.0f;

			FCollisionQueryParams Params(SCENE_QUERY_STAT(TrafficObstacleSweep), false);
			Params.AddIgnoredActor(this);
			Params.AddIgnoredActors(TraceIgnoreActors);

			FCollisionObjectQueryParams ObjParams;
			ObjParams.AddObjectTypesToQuery(ECC_Pawn);
			ObjParams.AddObjectTypesToQuery(ECC_Vehicle);
			ObjParams.AddObjectTypesToQuery(ECC_PhysicsBody);

			FHitResult Hit;
			if (World->SweepSingleByObjectType(Hit, Start, End, FQuat::Identity, ObjParams, FCollisionShape::MakeSphere(95.0f), Params))
			{
				CachedObstacleGapCm = Hit.Distance;
			}
		}
		EffectiveGap = FMath::Min(EffectiveGap, CachedObstacleGapCm);
	}

	// 2. Smooth AAA headway speed control
	const float LaneLimit = FMath::Min(CruiseSpeedCmS, AssignedLane->SpeedLimitCmS);
	float TargetSpeed = LaneLimit;
	if (EffectiveGap < BrakeStartGapCm)
	{
		const float Alpha = FMath::Clamp((EffectiveGap - MinHeadwayGapCm) / FMath::Max(BrakeStartGapCm - MinHeadwayGapCm, 1.0f), 0.0f, 1.0f);
		TargetSpeed = LaneLimit * Alpha * Alpha;
	}

	bIsBraking = (TargetSpeed < CurrentSpeedCmS - 30.0f) || (TargetSpeed < 50.0f);
	if (CurrentSpeedCmS < TargetSpeed)
	{
		CurrentSpeedCmS = FMath::Min(TargetSpeed, CurrentSpeedCmS + MaxAccelerationCmS2 * DeltaTime);
	}
	else
	{
		CurrentSpeedCmS = FMath::Max(TargetSpeed, CurrentSpeedCmS - MaxBrakingCmS2 * DeltaTime);
	}

	// 3. Advance along spline
	const float StepCm = CurrentSpeedCmS * DeltaTime;
	DistanceAlongLane += StepCm;
	TotalDistanceTraveledCm += StepCm;
	if (AssignedLane->LaneSpline->IsClosedLoop())
	{
		DistanceAlongLane = FMath::Fmod(DistanceAlongLane, LaneLen);
		if (DistanceAlongLane < 0.0f) DistanceAlongLane += LaneLen;
	}
	else if (DistanceAlongLane > LaneLen)
	{
		DistanceAlongLane = 0.0f;
	}

	// 4. Compute spline transform + Near-LOD 2-point ground-snapping & pitch alignment
	FVector TargetLoc;
	FRotator TargetRot;
	AssignedLane->GetTransformAtDistance(DistanceAlongLane, TargetLoc, TargetRot);

	float DesiredZ = TargetLoc.Z + GroundZOffsetCm;
	float DesiredPitch = FMath::Clamp(TargetRot.Pitch, -12.0f, 12.0f);

	if (bNearLOD && World)
	{
		FCollisionQueryParams GroundParams(SCENE_QUERY_STAT(TrafficGroundSnap), false);
		GroundParams.AddIgnoredActor(this);
		GroundParams.AddIgnoredActors(TraceIgnoreActors);

		const FVector Fwd2D = FVector(TargetRot.Vector().X, TargetRot.Vector().Y, 0.0f).GetSafeNormal();
		const FVector FrontPt = TargetLoc + Fwd2D * 165.0f;
		const FVector RearPt = TargetLoc - Fwd2D * 165.0f;

		FHitResult HitF, HitR;
		const bool bHitF = World->LineTraceSingleByChannel(HitF, FrontPt + FVector(0, 0, 180.0f), FrontPt - FVector(0, 0, 260.0f), ECC_WorldStatic, GroundParams);
		const bool bHitR = World->LineTraceSingleByChannel(HitR, RearPt + FVector(0, 0, 180.0f), RearPt - FVector(0, 0, 260.0f), ECC_WorldStatic, GroundParams);

		if (bHitF && bHitR)
		{
			DesiredZ = 0.5f * (HitF.ImpactPoint.Z + HitR.ImpactPoint.Z) + GroundZOffsetCm;
			DesiredPitch = FMath::RadiansToDegrees(FMath::Atan2(HitF.ImpactPoint.Z - HitR.ImpactPoint.Z, 330.0f));
			DesiredPitch = FMath::Clamp(DesiredPitch, -12.0f, 12.0f);
		}
		else if (bHitF)
		{
			DesiredZ = HitF.ImpactPoint.Z + GroundZOffsetCm;
		}
		else if (bHitR)
		{
			DesiredZ = HitR.ImpactPoint.Z + GroundZOffsetCm;
		}
	}

	if (!bHasSmoothedInit)
	{
		SmoothedGroundZ = DesiredZ;
		SmoothedPitch = DesiredPitch;
		bHasSmoothedInit = true;
	}
	else
	{
		SmoothedGroundZ = FMath::FInterpTo(SmoothedGroundZ, DesiredZ, DeltaTime, 12.0f);
		SmoothedPitch = FMath::FInterpTo(SmoothedPitch, DesiredPitch, DeltaTime, 10.0f);
	}

	TargetLoc.Z = SmoothedGroundZ;
	const FRotator CurrentRot = GetActorRotation();
	const FRotator DesiredRot(SmoothedPitch, TargetRot.Yaw, 0.0f);
	const FRotator FinalRot = bNearLOD ? FMath::RInterpTo(CurrentRot, DesiredRot, DeltaTime, 10.0f) : DesiredRot;

	SetActorLocationAndRotation(TargetLoc, FinalRot, false, nullptr, ETeleportType::None);
}
