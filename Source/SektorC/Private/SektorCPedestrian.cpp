#include "SektorCPedestrian.h"
#include "SektorCSidewalkSpline.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SplineComponent.h"
#include "Animation/AnimSequence.h"
#include "Engine/World.h"

ASektorCPedestrian::ASektorCPedestrian()
{
	PrimaryActorTick.bCanEverTick = false;

	RootComp = CreateDefaultSubobject<USceneComponent>(TEXT("RootComp"));
	SetRootComponent(RootComp);
	RootComp->SetMobility(EComponentMobility::Movable);

	BaseMesh = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("BaseMesh"));
	BaseMesh->SetupAttachment(RootComp);
	BaseMesh->SetRelativeRotation(FRotator(0.0f, -90.0f, 0.0f));
	BaseMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	BaseMesh->SetCastShadow(true);

	auto MakeFollower = [this](const TCHAR* Name) -> USkeletalMeshComponent*
	{
		USkeletalMeshComponent* Comp = CreateDefaultSubobject<USkeletalMeshComponent>(Name);
		Comp->SetupAttachment(BaseMesh);
		Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Comp->SetCastShadow(true);
		return Comp;
	};

	BodyMesh = MakeFollower(TEXT("BodyMesh"));
	TopMesh = MakeFollower(TEXT("TopMesh"));
	BottomMesh = MakeFollower(TEXT("BottomMesh"));
	ShoesMesh = MakeFollower(TEXT("ShoesMesh"));
	FaceMesh = MakeFollower(TEXT("FaceMesh"));
}

void ASektorCPedestrian::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	ApplyModularSetup();
}

void ASektorCPedestrian::BeginPlay()
{
	Super::BeginPlay();
	ApplyModularSetup();
	SnapToSidewalkImmediate();
}

void ASektorCPedestrian::ApplyModularSetup()
{
	if (!BaseMesh) return;

	// Leader Pose Component trick (UE5 CitySample / MetaHuman AAA optimization: 1 skeleton evaluated instead of 5!)
	USkeletalMeshComponent* Followers[4] = { BodyMesh, TopMesh, BottomMesh, ShoesMesh };
	for (USkeletalMeshComponent* Comp : Followers)
	{
		if (Comp)
		{
			Comp->SetLeaderPoseComponent(BaseMesh);
			Comp->bEnableUpdateRateOptimizations = true;
			Comp->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
			Comp->bComponentUseFixedSkelBounds = true;
		}
	}

	if (FaceMesh)
	{
		FaceMesh->bEnableUpdateRateOptimizations = true;
		FaceMesh->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
		FaceMesh->bComponentUseFixedSkelBounds = true;
	}

	BaseMesh->bEnableUpdateRateOptimizations = true;
	BaseMesh->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
	BaseMesh->bComponentUseFixedSkelBounds = true;

	// Always start in Walk pose (never A-Pose!)
	if (WalkAnim)
	{
		BaseMesh->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		BaseMesh->SetAnimation(WalkAnim);
		BaseMesh->PlayAnimation(WalkAnim, true);
		BaseMesh->SetPlayRate(AnimPlayRate);
		if (StartAnimOffsetSec > 0.0f)
		{
			BaseMesh->SetPosition(StartAnimOffsetSec, false);
		}
		bIsIdle = false;
		bAnimInitialized = true;
	}
}

void ASektorCPedestrian::SetAnimationState(bool bIdle)
{
	if (!BaseMesh) return;
	if (bAnimInitialized && bIsIdle == bIdle) return;

	UAnimSequence* TargetAnim = bIdle ? (IdleAnim ? IdleAnim.Get() : WalkAnim.Get()) : WalkAnim.Get();
	if (!TargetAnim) return;

	BaseMesh->SetAnimationMode(EAnimationMode::AnimationSingleNode);
	BaseMesh->PlayAnimation(TargetAnim, true);
	BaseMesh->SetPlayRate(bIdle ? 1.0f : AnimPlayRate);
	bIsIdle = bIdle;
	bAnimInitialized = true;
}

void ASektorCPedestrian::UpdateLODByDistance(float DistToViewer)
{
	int32 DesiredLOD = 0; // 0 = auto
	if (DistToViewer > 14000.0f) DesiredLOD = 4;
	else if (DistToViewer > 7000.0f) DesiredLOD = 3;
	else if (DistToViewer > 3000.0f) DesiredLOD = 2;

	if (DesiredLOD == CurrentForcedLOD) return;
	CurrentForcedLOD = DesiredLOD;

	USkeletalMeshComponent* AllMeshes[6] = { BaseMesh, BodyMesh, TopMesh, BottomMesh, ShoesMesh, FaceMesh };
	for (USkeletalMeshComponent* Comp : AllMeshes)
	{
		if (Comp)
		{
			Comp->SetForcedLOD(DesiredLOD);
		}
	}
}

void ASektorCPedestrian::SnapToSidewalkImmediate()
{
	if (!AssignedSidewalk || !AssignedSidewalk->SidewalkSpline) return;

	USplineComponent* Spline = AssignedSidewalk->SidewalkSpline;
	const float Len = FMath::Max(Spline->GetSplineLength(), 1.0f);
	const float ClampedDist = Spline->IsClosedLoop()
		? FMath::Fmod(FMath::Fmod(DistanceAlongSidewalk, Len) + Len, Len)
		: FMath::Clamp(DistanceAlongSidewalk, 0.0f, Len);

	FVector Loc = Spline->GetLocationAtDistanceAlongSpline(ClampedDist, ESplineCoordinateSpace::World);
	const FVector Right = Spline->GetRightVectorAtDistanceAlongSpline(ClampedDist, ESplineCoordinateSpace::World);
	FVector Dir = Spline->GetDirectionAtDistanceAlongSpline(ClampedDist, ESplineCoordinateSpace::World) * (WalkDirection >= 0 ? 1.0f : -1.0f);

	Loc += Right * LateralOffsetCm;
	SmoothedGroundZ = Loc.Z;
	bHasSmoothedZ = true;

	const FRotator Rot(0.0f, Dir.Rotation().Yaw, 0.0f);
	SetActorLocationAndRotation(Loc, Rot, false, nullptr, ETeleportType::TeleportPhysics);
}

void ASektorCPedestrian::StepPedestrian(float DeltaTime, float DistToViewer, bool bShouldYield, bool bNearLOD)
{
	if (!AssignedSidewalk || !AssignedSidewalk->SidewalkSpline || DeltaTime <= KINDA_SMALL_NUMBER)
	{
		return;
	}

	UpdateLODByDistance(DistToViewer);

	if (bShouldYield)
	{
		SetAnimationState(true);
		return;
	}

	SetAnimationState(false);

	USplineComponent* Spline = AssignedSidewalk->SidewalkSpline;
	const float Len = Spline->GetSplineLength();
	if (Len < 100.0f) return;

	const float StepCm = WalkSpeedCmS * DeltaTime;
	DistanceAlongSidewalk += (WalkDirection >= 0 ? StepCm : -StepCm);
	TotalDistanceWalkedCm += StepCm;

	if (Spline->IsClosedLoop())
	{
		DistanceAlongSidewalk = FMath::Fmod(FMath::Fmod(DistanceAlongSidewalk, Len) + Len, Len);
	}
	else
	{
		if (DistanceAlongSidewalk >= Len)
		{
			DistanceAlongSidewalk = Len;
			WalkDirection = -1;
			LateralOffsetCm = -LateralOffsetCm;
		}
		else if (DistanceAlongSidewalk <= 0.0f)
		{
			DistanceAlongSidewalk = 0.0f;
			WalkDirection = 1;
			LateralOffsetCm = -LateralOffsetCm;
		}
	}

	FVector TargetLoc = Spline->GetLocationAtDistanceAlongSpline(DistanceAlongSidewalk, ESplineCoordinateSpace::World);
	const FVector Right = Spline->GetRightVectorAtDistanceAlongSpline(DistanceAlongSidewalk, ESplineCoordinateSpace::World);
	const FVector Dir = Spline->GetDirectionAtDistanceAlongSpline(DistanceAlongSidewalk, ESplineCoordinateSpace::World) * (WalkDirection >= 0 ? 1.0f : -1.0f);

	TargetLoc += Right * LateralOffsetCm;

	float DesiredZ = TargetLoc.Z;
	if (bNearLOD)
	{
		if (UWorld* World = GetWorld())
		{
			FCollisionQueryParams Params(SCENE_QUERY_STAT(PedestrianGroundSnap), false);
			Params.AddIgnoredActor(this);
			FHitResult Hit;
			if (World->LineTraceSingleByChannel(Hit, TargetLoc + FVector(0, 0, 120.0f), TargetLoc - FVector(0, 0, 180.0f), ECC_WorldStatic, Params))
			{
				// Guard against snapping onto a wall/hedge (>85cm step jump)
				if (FMath::Abs(Hit.ImpactPoint.Z - TargetLoc.Z) < 85.0f)
				{
					DesiredZ = Hit.ImpactPoint.Z;
				}
			}
		}
	}

	if (!bHasSmoothedZ)
	{
		SmoothedGroundZ = DesiredZ;
		bHasSmoothedZ = true;
	}
	else
	{
		SmoothedGroundZ = FMath::FInterpTo(SmoothedGroundZ, DesiredZ, DeltaTime, 10.0f);
	}
	TargetLoc.Z = SmoothedGroundZ;

	const FRotator DesiredRot(0.0f, Dir.Rotation().Yaw, 0.0f);
	const FRotator FinalRot = bNearLOD ? FMath::RInterpTo(GetActorRotation(), DesiredRot, DeltaTime, 7.0f) : DesiredRot;
	SetActorLocationAndRotation(TargetLoc, FinalRot, false, nullptr, ETeleportType::None);
}
