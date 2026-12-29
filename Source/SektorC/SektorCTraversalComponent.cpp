#include "SektorCTraversalComponent.h"

#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PhysicsVolume.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

TArray<FSektorCDownspout> USektorCTraversalComponent::Downspouts;
bool USektorCTraversalComponent::bDownspoutsLoaded = false;

USektorCTraversalComponent::USektorCTraversalComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickGroup = TG_PrePhysics;
}

void USektorCTraversalComponent::EnsureDownspoutsLoaded()
{
	if (bDownspoutsLoaded)
	{
		return;
	}
	bDownspoutsLoaded = true;
	Downspouts.Reset();

	const FString CsvPath = FPaths::ProjectContentDir() / TEXT("SektorC/Data/Downspouts.csv");
	TArray<FString> Lines;
	if (!FFileHelper::LoadFileToStringArray(Lines, *CsvPath))
	{
		UE_LOG(LogTemp, Warning, TEXT("SektorCTraversal: Could not load Downspouts.csv at %s"), *CsvPath);
		return;
	}

	Downspouts.Reserve(Lines.Num());
	for (int32 i = 1; i < Lines.Num(); ++i)
	{
		TArray<FString> Cols;
		Lines[i].ParseIntoArray(Cols, TEXT(","), true);
		if (Cols.Num() < 6)
		{
			continue;
		}
		FSektorCDownspout Entry;
		Entry.XY.X = FCString::Atof(*Cols[0]);
		Entry.XY.Y = FCString::Atof(*Cols[1]);
		Entry.ZBot = FCString::Atof(*Cols[2]);
		Entry.ZTop = FCString::Atof(*Cols[3]);
		Entry.OutNormal.X = FCString::Atof(*Cols[4]);
		Entry.OutNormal.Y = FCString::Atof(*Cols[5]);
		Entry.OutNormal.Normalize();
		Downspouts.Add(Entry);
	}

	UE_LOG(LogTemp, Log, TEXT("SektorCTraversal: Loaded %d Chemnitz downspouts from %s"), Downspouts.Num(), *CsvPath);
}

int32 USektorCTraversalComponent::GetLoadedDownspoutCount()
{
	EnsureDownspoutsLoaded();
	return Downspouts.Num();
}

void USektorCTraversalComponent::BeginPlay()
{
	Super::BeginPlay();

	EnsureDownspoutsLoaded();

	OwnerChar = Cast<ACharacter>(GetOwner());
	if (OwnerChar.IsValid())
	{
		MoveComp = OwnerChar->GetCharacterMovement();
		if (MoveComp.IsValid())
		{
			bSavedOrientRotToMove = MoveComp->bOrientRotationToMovement;
		}
		if (USkeletalMeshComponent* Mesh = OwnerChar->GetMesh())
		{
			SavedMeshRelLoc = Mesh->GetRelativeLocation();
			SavedMeshRelRot = Mesh->GetRelativeRotation();
			bSavedMeshRelTransform = true;
		}
	}

	CacheWaterVolumes();
}

void USektorCTraversalComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	ForceExitTraversal();
	Super::EndPlay(EndPlayReason);
}

void USektorCTraversalComponent::CacheWaterVolumes()
{
	CachedWaterBoxes.Reset();
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	for (TActorIterator<APhysicsVolume> It(World); It; ++It)
	{
		APhysicsVolume* Vol = *It;
		if (IsValid(Vol) && Vol->bWaterVolume)
		{
			const FBox Box = Vol->GetComponentsBoundingBox(true);
			if (Box.IsValid)
			{
				CachedWaterBoxes.Add(Box);
			}
		}
	}

	// Fallback Schlossteich water bounds in L_Schlossberg if no PhysicsVolume bounds were collected
	if (CachedWaterBoxes.Num() == 0)
	{
		CachedWaterBoxes.Add(FBox(FVector(-16905.f, -12450.f, -50.f), FVector(43365.f, 38775.f, DefaultWaterSurfaceZ)));
	}
}

bool USektorCTraversalComponent::QueryWaterAtLocation(const FVector& Loc, float& OutWaterSurfaceZ) const
{
	// 1. Primary check via UE PhysicsVolume (bWaterVolume == true)
	if (MoveComp.IsValid())
	{
		if (APhysicsVolume* PhysVol = MoveComp->GetPhysicsVolume())
		{
			if (PhysVol->bWaterVolume)
			{
				const FBox Box = PhysVol->GetComponentsBoundingBox(true);
				OutWaterSurfaceZ = Box.IsValid ? FMath::Min(Box.Max.Z, DefaultWaterSurfaceZ) : DefaultWaterSurfaceZ;
				return true;
			}
		}
	}

	// 2. Secondary check via cached water boxes (guarantees Schlossteich detection even at exact surface Z)
	for (const FBox& Box : CachedWaterBoxes)
	{
		if (Loc.X >= Box.Min.X && Loc.X <= Box.Max.X &&
			Loc.Y >= Box.Min.Y && Loc.Y <= Box.Max.Y &&
			Loc.Z >= Box.Min.Z - 100.f && Loc.Z <= Box.Max.Z + 80.f)
		{
			OutWaterSurfaceZ = FMath::Min(Box.Max.Z, DefaultWaterSurfaceZ);
			return true;
		}
	}

	return false;
}

void USektorCTraversalComponent::SetMoveInputSuppressed(bool bSuppress)
{
	if (bMoveInputIgnored == bSuppress)
	{
		return;
	}
	if (OwnerChar.IsValid())
	{
		if (APlayerController* PC = Cast<APlayerController>(OwnerChar->GetController()))
		{
			PC->SetIgnoreMoveInput(bSuppress);
			bMoveInputIgnored = bSuppress;
		}
	}
	if (!bSuppress)
	{
		bMoveInputIgnored = false;
	}
}

void USektorCTraversalComponent::ForceExitTraversal()
{
	if (ClimbMode != ESektorCClimbMode::None)
	{
		StopClimbing(false);
	}
	if (SwimState != ESektorCSwimState::None)
	{
		ExitWaterToWalking();
	}
	SetMoveInputSuppressed(false);
	ResetProceduralVisuals();
}

void USektorCTraversalComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (!OwnerChar.IsValid() || !MoveComp.IsValid())
	{
		return;
	}

	// Pause automatically when player is in a vehicle or character is hidden/unpossessed
	APlayerController* PC = Cast<APlayerController>(OwnerChar->GetController());
	if (!PC || OwnerChar->IsHidden())
	{
		if (ClimbMode != ESektorCClimbMode::None || SwimState != ESektorCSwimState::None)
		{
			ForceExitTraversal();
		}
		return;
	}

	// Mantling / Water-Exit interpolation takes priority
	if (ClimbMode == ESektorCClimbMode::Mantling || SwimState == ESektorCSwimState::ExitingWater)
	{
		TickMantling(DeltaTime);
		return;
	}

	// Water detection & swimming
	UpdateWaterDetection(DeltaTime);
	if (SwimState == ESektorCSwimState::Surface || SwimState == ESektorCSwimState::Underwater)
	{
		bCanGrabDownspout = false;
		bCanGrabFacade = false;
		TickSwimming(DeltaTime, PC);
		return;
	}

	// Active climbing
	if (ClimbMode == ESektorCClimbMode::Downspout)
	{
		TickDownspoutClimb(DeltaTime, PC);
		return;
	}
	if (ClimbMode == ESektorCClimbMode::FacadeWindow)
	{
		TickFacadeClimb(DeltaTime, PC);
		return;
	}

	// Normal walking/falling -> scan for nearby downspouts and windows/facades
	TickClimbDetection();
}

bool USektorCTraversalComponent::FindNearestDownspout(const FVector& Loc, const FVector& Forward, float MaxRadius, int32& OutIndex) const
{
	OutIndex = INDEX_NONE;
	const float MaxRadiusSq = MaxRadius * MaxRadius;
	float BestScore = MAX_FLT;

	const FVector2D Loc2D(Loc.X, Loc.Y);
	const FVector2D Fwd2D = FVector2D(Forward.X, Forward.Y).GetSafeNormal();

	for (int32 i = 0; i < Downspouts.Num(); ++i)
	{
		const FSektorCDownspout& DS = Downspouts[i];
		if (Loc.Z < DS.ZBot - 80.f || Loc.Z > DS.ZTop + 60.f)
		{
			continue;
		}
		const float DistSq = FVector2D::DistSquared(Loc2D, DS.XY);
		if (DistSq > MaxRadiusSq)
		{
			continue;
		}

		// Prefer downspouts in front of the player, but allow very close (<75cm) in any direction
		const FVector2D ToDS = (DS.XY - Loc2D).GetSafeNormal();
		const float Dot = FVector2D::DotProduct(Fwd2D, ToDS);
		if (DistSq > 75.f * 75.f && Dot < 0.15f)
		{
			continue;
		}

		const float Score = DistSq * (1.25f - 0.35f * FMath::Max(0.f, Dot));
		if (Score < BestScore)
		{
			BestScore = Score;
			OutIndex = i;
		}
	}

	return OutIndex != INDEX_NONE;
}

bool USektorCTraversalComponent::TraceFacade(const FVector& Origin, const FVector& Direction, float Distance, FHitResult& OutHit) const
{
	UWorld* World = GetWorld();
	if (!World || !OwnerChar.IsValid())
	{
		return false;
	}

	FCollisionQueryParams Params(SCENE_QUERY_STAT(SektorCClimbTrace), false, OwnerChar.Get());
	Params.bReturnPhysicalMaterial = false;

	const FVector DirNorm = Direction.GetSafeNormal2D();
	if (DirNorm.IsNearlyZero())
	{
		return false;
	}

	// Trace at chest height first, then head and knee heights to reliably catch window recesses, sills & ledges
	const float HeightOffsets[3] = { 30.f, 70.f, -20.f };
	for (int32 i = 0; i < 3; ++i)
	{
		const FVector Start = Origin + FVector(0.f, 0.f, HeightOffsets[i]);
		const FVector End = Start + DirNorm * Distance;
		FHitResult Hit;
		if (World->SweepSingleByChannel(Hit, Start, End, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(14.f), Params))
		{
			// Must be a nearly vertical surface (wall, window frame, cornice, facade)
			if (FMath::Abs(Hit.ImpactNormal.Z) < 0.35f)
			{
				// Ignore pawns/vehicles
				if (Hit.GetActor() && !Hit.GetActor()->IsA(APawn::StaticClass()))
				{
					OutHit = Hit;
					return true;
				}
			}
		}
	}

	return false;
}

void USektorCTraversalComponent::TickClimbDetection()
{
	bCanGrabDownspout = false;
	bCanGrabFacade = false;
	CandidateDownspoutIdx = INDEX_NONE;

	if (!OwnerChar.IsValid())
	{
		return;
	}

	UWorld* World = GetWorld();
	if (World && World->GetTimeSeconds() - LastClimbReleaseTime < 0.35)
	{
		return;
	}

	const FVector Loc = OwnerChar->GetActorLocation();
	FVector Forward = OwnerChar->GetActorForwardVector();
	if (APlayerController* PC = Cast<APlayerController>(OwnerChar->GetController()))
	{
		const FRotator CtrlRot = PC->GetControlRotation();
		Forward = FRotationMatrix(FRotator(0.f, CtrlRot.Yaw, 0.f)).GetUnitAxis(EAxis::X);
	}

	// 1. Check nearby Fallrohr (Downspout)
	if (FindNearestDownspout(Loc, Forward, DownspoutDetectRadius, CandidateDownspoutIdx))
	{
		bCanGrabDownspout = true;
		return;
	}

	// 2. Check nearby building facade / window / ledge
	FHitResult Hit;
	if (TraceFacade(Loc, Forward, FacadeDetectDistance, Hit))
	{
		// Verify wall extends high enough to be climbable (at least 110cm above feet)
		FHitResult UpperHit;
		FCollisionQueryParams Params(SCENE_QUERY_STAT(SektorCClimbHeightCheck), false, OwnerChar.Get());
		const FVector UpperStart = Loc + FVector(0.f, 0.f, 55.f);
		const FVector UpperEnd = UpperStart - Hit.ImpactNormal * (FacadeDetectDistance + 25.f);
		const bool bHasUpperWall = World && World->LineTraceSingleByChannel(UpperHit, UpperStart, UpperEnd, ECC_Visibility, Params);
		if (bHasUpperWall || MoveComp->IsFalling())
		{
			bCanGrabFacade = true;
			CandidateFacadeHit = Hit;
		}
	}
}

void USektorCTraversalComponent::OnGrabPressed()
{
	if (!OwnerChar.IsValid() || !MoveComp.IsValid())
	{
		return;
	}

	if (ClimbMode != ESektorCClimbMode::None)
	{
		StopClimbing(false);
		return;
	}

	if (SwimState != ESektorCSwimState::None)
	{
		return;
	}

	TickClimbDetection();

	if (bCanGrabDownspout && CandidateDownspoutIdx != INDEX_NONE)
	{
		EnterDownspoutClimb(CandidateDownspoutIdx);
	}
	else if (bCanGrabFacade)
	{
		EnterFacadeClimb(CandidateFacadeHit);
	}
}

void USektorCTraversalComponent::OnSpacePressed()
{
	if (!OwnerChar.IsValid() || !MoveComp.IsValid())
	{
		return;
	}

	APlayerController* PC = Cast<APlayerController>(OwnerChar->GetController());

	// 1. Swimming -> check shore mantle first
	if (SwimState == ESektorCSwimState::Surface || SwimState == ESektorCSwimState::Underwater)
	{
		if (TryWaterShoreMantle(PC))
		{
			return;
		}
		return;
	}

	// 2. Active climbing -> S + Space = wall jump off; otherwise try mantle or upward hop
	if (ClimbMode == ESektorCClimbMode::Downspout || ClimbMode == ESektorCClimbMode::FacadeWindow)
	{
		const bool bHoldingBack = PC && PC->IsInputKeyDown(EKeys::S);
		if (bHoldingBack)
		{
			StopClimbing(true);
			return;
		}

		FVector MantleTarget;
		if (CheckCanMantle(ActiveWallNormal, MantleTarget))
		{
			StartMantle(MantleTarget, false);
			return;
		}

		// Quick Saboteur-style upward leap along wall/pipe
		const FVector Loc = OwnerChar->GetActorLocation();
		const FVector HopTarget = Loc + FVector(0.f, 0.f, 75.f);
		if (ClimbMode == ESektorCClimbMode::Downspout && Downspouts.IsValidIndex(ActiveDownspoutIdx))
		{
			const float MaxZ = Downspouts[ActiveDownspoutIdx].ZTop + 15.f;
			OwnerChar->SetActorLocation(FVector(Loc.X, Loc.Y, FMath::Min(HopTarget.Z, MaxZ)), true);
		}
		else
		{
			OwnerChar->SetActorLocation(HopTarget, true);
		}
		return;
	}

	// 3. On foot / airborne -> grab downspout if right in front, or grab facade while airborne
	TickClimbDetection();
	if (bCanGrabDownspout && CandidateDownspoutIdx != INDEX_NONE)
	{
		EnterDownspoutClimb(CandidateDownspoutIdx);
	}
	else if (bCanGrabFacade && MoveComp->IsFalling())
	{
		EnterFacadeClimb(CandidateFacadeHit);
	}
}

void USektorCTraversalComponent::OnReleaseOrDivePressed()
{
	if (!OwnerChar.IsValid())
	{
		return;
	}

	if (ClimbMode == ESektorCClimbMode::Downspout || ClimbMode == ESektorCClimbMode::FacadeWindow)
	{
		StopClimbing(false);
		return;
	}

	if (SwimState == ESektorCSwimState::Surface)
	{
		SwimState = ESektorCSwimState::Underwater;
	}
}

void USektorCTraversalComponent::EnterDownspoutClimb(int32 DownspoutIdx)
{
	if (!Downspouts.IsValidIndex(DownspoutIdx) || !OwnerChar.IsValid() || !MoveComp.IsValid())
	{
		return;
	}

	const FSektorCDownspout& DS = Downspouts[DownspoutIdx];
	ActiveDownspoutIdx = DownspoutIdx;
	ActiveWallNormal = FVector(DS.OutNormal.X, DS.OutNormal.Y, 0.f).GetSafeNormal();
	if (ActiveWallNormal.IsNearlyZero())
	{
		ActiveWallNormal = -OwnerChar->GetActorForwardVector().GetSafeNormal2D();
	}

	ClimbMode = ESektorCClimbMode::Downspout;
	MoveComp->StopMovementImmediately();
	MoveComp->SetMovementMode(MOVE_Flying);
	MoveComp->bOrientRotationToMovement = false;
	SetMoveInputSuppressed(true);

	const float HalfHeight = OwnerChar->GetCapsuleComponent() ? OwnerChar->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 88.f;
	const float ClampedZ = FMath::Clamp(OwnerChar->GetActorLocation().Z, DS.ZBot + HalfHeight, DS.ZTop + 10.f);
	const FVector SnapLoc(
		DS.XY.X + ActiveWallNormal.X * (WallOffsetFromSurface - 6.f),
		DS.XY.Y + ActiveWallNormal.Y * (WallOffsetFromSurface - 6.f),
		ClampedZ);

	const FRotator FacePipeRot = (-ActiveWallNormal).Rotation();
	OwnerChar->SetActorLocationAndRotation(SnapLoc, FRotator(0.f, FacePipeRot.Yaw, 0.f), true);
}

void USektorCTraversalComponent::EnterFacadeClimb(const FHitResult& WallHit)
{
	if (!OwnerChar.IsValid() || !MoveComp.IsValid())
	{
		return;
	}

	ActiveDownspoutIdx = INDEX_NONE;
	ActiveWallNormal = FVector(WallHit.ImpactNormal.X, WallHit.ImpactNormal.Y, 0.f).GetSafeNormal();
	if (ActiveWallNormal.IsNearlyZero())
	{
		return;
	}
	ActiveWallPoint = WallHit.ImpactPoint;

	ClimbMode = ESektorCClimbMode::FacadeWindow;
	MoveComp->StopMovementImmediately();
	MoveComp->SetMovementMode(MOVE_Flying);
	MoveComp->bOrientRotationToMovement = false;
	SetMoveInputSuppressed(true);

	const FVector SnapLoc(
		WallHit.ImpactPoint.X + ActiveWallNormal.X * WallOffsetFromSurface,
		WallHit.ImpactPoint.Y + ActiveWallNormal.Y * WallOffsetFromSurface,
		OwnerChar->GetActorLocation().Z);

	const FRotator FaceWallRot = (-ActiveWallNormal).Rotation();
	OwnerChar->SetActorLocationAndRotation(SnapLoc, FRotator(0.f, FaceWallRot.Yaw, 0.f), true);
}

void USektorCTraversalComponent::StopClimbing(bool bWallJumpBack)
{
	if (UWorld* World = GetWorld())
	{
		LastClimbReleaseTime = World->GetTimeSeconds();
	}

	const FVector PushNormal = ActiveWallNormal;
	ClimbMode = ESektorCClimbMode::None;
	ActiveDownspoutIdx = INDEX_NONE;
	SetMoveInputSuppressed(false);
	ResetProceduralVisuals();

	if (MoveComp.IsValid())
	{
		MoveComp->bOrientRotationToMovement = bSavedOrientRotToMove;
		MoveComp->SetMovementMode(MOVE_Falling);
		if (bWallJumpBack)
		{
			MoveComp->Velocity = PushNormal * 420.f + FVector(0.f, 0.f, 340.f);
			if (OwnerChar.IsValid())
			{
				OwnerChar->SetActorRotation(FRotator(0.f, PushNormal.Rotation().Yaw, 0.f));
			}
		}
		else
		{
			MoveComp->Velocity = PushNormal * 120.f;
		}
	}
}

bool USektorCTraversalComponent::CheckCanMantle(const FVector& WallNormal, FVector& OutMantleTarget) const
{
	UWorld* World = GetWorld();
	if (!World || !OwnerChar.IsValid())
	{
		return false;
	}

	const FVector Loc = OwnerChar->GetActorLocation();
	const FVector IntoWall = -WallNormal.GetSafeNormal2D();
	const float HalfHeight = OwnerChar->GetCapsuleComponent() ? OwnerChar->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 88.f;

	FCollisionQueryParams Params(SCENE_QUERY_STAT(SektorCMantleCheck), false, OwnerChar.Get());

	// 1. Head clearance check: above the ledge must be open
	const FVector HeadStart = Loc + FVector(0.f, 0.f, HalfHeight + 25.f);
	const FVector HeadEnd = HeadStart + IntoWall * 95.f;
	FHitResult HeadHit;
	if (World->LineTraceSingleByChannel(HeadHit, HeadStart, HeadEnd, ECC_Visibility, Params))
	{
		return false;
	}

	// 2. Downward trace onto the roof / balcony / window ledge ahead
	const FVector DownStart = HeadEnd + FVector(0.f, 0.f, 55.f);
	const FVector DownEnd = DownStart - FVector(0.f, 0.f, 210.f);
	FHitResult FloorHit;
	if (World->LineTraceSingleByChannel(FloorHit, DownStart, DownEnd, ECC_Visibility, Params))
	{
		if (FloorHit.ImpactNormal.Z > 0.60f)
		{
			OutMantleTarget = FloorHit.ImpactPoint + FVector(0.f, 0.f, HalfHeight + 6.f);
			return true;
		}
	}

	return false;
}

void USektorCTraversalComponent::StartMantle(const FVector& TargetLocation, bool bFromWater)
{
	if (!OwnerChar.IsValid() || !MoveComp.IsValid())
	{
		return;
	}

	MantleStartLoc = OwnerChar->GetActorLocation();
	MantleTargetLoc = TargetLocation;
	MantleElapsed = 0.f;
	bMantleFromWater = bFromWater;

	if (bFromWater)
	{
		SwimState = ESektorCSwimState::ExitingWater;
	}
	else
	{
		ClimbMode = ESektorCClimbMode::Mantling;
	}

	MoveComp->StopMovementImmediately();
	MoveComp->SetMovementMode(MOVE_Flying);
	SetMoveInputSuppressed(true);
}

void USektorCTraversalComponent::TickMantling(float DeltaTime)
{
	if (!OwnerChar.IsValid() || !MoveComp.IsValid())
	{
		return;
	}

	MantleElapsed += DeltaTime;
	const float Alpha = FMath::Clamp(MantleElapsed / FMath::Max(0.1f, MantleDuration), 0.f, 1.f);

	// Two-stage smooth arc: rise cleanly over edge first, then step forward
	const float ZAlpha = FMath::InterpEaseOut(0.f, 1.f, FMath::Clamp(Alpha * 1.35f, 0.f, 1.f), 2.0f);
	const float XYAlpha = FMath::InterpEaseInOut(0.f, 1.f, FMath::Clamp((Alpha - 0.15f) / 0.85f, 0.f, 1.f), 2.0f);

	FVector NewLoc;
	NewLoc.X = FMath::Lerp(MantleStartLoc.X, MantleTargetLoc.X, XYAlpha);
	NewLoc.Y = FMath::Lerp(MantleStartLoc.Y, MantleTargetLoc.Y, XYAlpha);
	NewLoc.Z = FMath::Lerp(MantleStartLoc.Z, MantleTargetLoc.Z, ZAlpha);

	OwnerChar->SetActorLocation(NewLoc, false);

	if (Alpha >= 1.f)
	{
		ClimbMode = ESektorCClimbMode::None;
		SwimState = ESektorCSwimState::None;
		ActiveDownspoutIdx = INDEX_NONE;
		SetMoveInputSuppressed(false);
		ResetProceduralVisuals();

		MoveComp->bOrientRotationToMovement = bSavedOrientRotToMove;
		MoveComp->SetMovementMode(MOVE_Walking);
		MoveComp->StopMovementImmediately();
	}
}

void USektorCTraversalComponent::TickDownspoutClimb(float DeltaTime, APlayerController* PC)
{
	if (!Downspouts.IsValidIndex(ActiveDownspoutIdx) || !OwnerChar.IsValid() || !MoveComp.IsValid())
	{
		StopClimbing(false);
		return;
	}

	const FSektorCDownspout& DS = Downspouts[ActiveDownspoutIdx];
	const float UpInput = (PC->IsInputKeyDown(EKeys::W) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::S) ? 1.f : 0.f);
	const float RightInput = (PC->IsInputKeyDown(EKeys::D) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::A) ? 1.f : 0.f);
	const bool bFast = PC->IsInputKeyDown(EKeys::LeftShift);

	const float HalfHeight = OwnerChar->GetCapsuleComponent() ? OwnerChar->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 88.f;
	const FVector CurLoc = OwnerChar->GetActorLocation();

	// Lateral transition from downspout directly onto adjacent window/facade!
	if (FMath::Abs(RightInput) > 0.5f)
	{
		const FVector RightDir = FVector::CrossProduct(FVector::UpVector, ActiveWallNormal).GetSafeNormal();
		const FVector SideProbeOrigin = CurLoc + RightDir * (RightInput * 68.f);
		FHitResult SideWallHit;
		if (TraceFacade(SideProbeOrigin, -ActiveWallNormal, 115.f, SideWallHit))
		{
			EnterFacadeClimb(SideWallHit);
			return;
		}
	}

	// Vertical climbing along downspout
	const float Speed = bFast ? DownspoutFastSpeed : DownspoutClimbSpeed;
	float NewZ = CurLoc.Z + UpInput * Speed * DeltaTime;

	// Reached top of downspout -> attempt smooth mantle onto roof/eave
	if (UpInput > 0.1f && NewZ >= DS.ZTop - 35.f)
	{
		FVector MantleTarget;
		if (CheckCanMantle(ActiveWallNormal, MantleTarget))
		{
			StartMantle(MantleTarget, false);
			return;
		}
	}

	// Reached ground while climbing down -> smoothly step off to walking
	if (UpInput < -0.1f && NewZ <= DS.ZBot + HalfHeight + 12.f)
	{
		StopClimbing(false);
		MoveComp->SetMovementMode(MOVE_Walking);
		return;
	}

	NewZ = FMath::Clamp(NewZ, DS.ZBot + HalfHeight, DS.ZTop + 10.f);
	const FVector TargetLoc(
		DS.XY.X + ActiveWallNormal.X * (WallOffsetFromSurface - 6.f),
		DS.XY.Y + ActiveWallNormal.Y * (WallOffsetFromSurface - 6.f),
		NewZ);

	OwnerChar->SetActorLocation(FMath::VInterpTo(CurLoc, TargetLoc, DeltaTime, 18.f), true);

	const FRotator TargetRot(0.f, (-ActiveWallNormal).Rotation().Yaw, 0.f);
	OwnerChar->SetActorRotation(FMath::RInterpTo(OwnerChar->GetActorRotation(), TargetRot, DeltaTime, 14.f));

	MoveComp->Velocity = FVector(0.f, 0.f, UpInput * Speed);
	UpdateProceduralVisuals(DeltaTime, FMath::Abs(UpInput) * (bFast ? 1.35f : 1.0f), false);
}

void USektorCTraversalComponent::TickFacadeClimb(float DeltaTime, APlayerController* PC)
{
	if (!OwnerChar.IsValid() || !MoveComp.IsValid())
	{
		StopClimbing(false);
		return;
	}

	UWorld* World = GetWorld();
	const float UpInput = (PC->IsInputKeyDown(EKeys::W) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::S) ? 1.f : 0.f);
	const float RightInput = (PC->IsInputKeyDown(EKeys::D) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::A) ? 1.f : 0.f);
	const bool bFast = PC->IsInputKeyDown(EKeys::LeftShift);

	const float Speed = bFast ? FacadeFastSpeed : FacadeClimbSpeed;
	const FVector RightDir = FVector::CrossProduct(FVector::UpVector, ActiveWallNormal).GetSafeNormal();
	const FVector CurLoc = OwnerChar->GetActorLocation();

	// Check mantle when climbing up near a roof/balcony/sill edge
	if (UpInput > 0.1f)
	{
		FVector MantleTarget;
		if (CheckCanMantle(ActiveWallNormal, MantleTarget))
		{
			StartMantle(MantleTarget, false);
			return;
		}
	}

	// Check ground touch when climbing down
	if (UpInput < -0.1f && World)
	{
		const float HalfHeight = OwnerChar->GetCapsuleComponent() ? OwnerChar->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 88.f;
		FCollisionQueryParams GroundParams(SCENE_QUERY_STAT(SektorCClimbGround), false, OwnerChar.Get());
		FHitResult GroundHit;
		if (World->LineTraceSingleByChannel(GroundHit, CurLoc, CurLoc - FVector(0.f, 0.f, HalfHeight + 16.f), ECC_Visibility, GroundParams))
		{
			if (GroundHit.ImpactNormal.Z > 0.65f)
			{
				StopClimbing(false);
				MoveComp->SetMovementMode(MOVE_Walking);
				return;
			}
		}
	}

	FVector MoveDir = RightDir * RightInput + FVector::UpVector * UpInput;
	if (!MoveDir.IsNearlyZero())
	{
		MoveDir.Normalize();
	}

	const FVector DesiredLoc = CurLoc + MoveDir * (Speed * DeltaTime);

	// Re-probe wall at DesiredLoc
	FHitResult WallHit;
	if (TraceFacade(DesiredLoc, -ActiveWallNormal, WallOffsetFromSurface + 65.f, WallHit))
	{
		ActiveWallNormal = FMath::VInterpNormalRotationTo(
			ActiveWallNormal,
			FVector(WallHit.ImpactNormal.X, WallHit.ImpactNormal.Y, 0.f).GetSafeNormal(),
			DeltaTime,
			360.f);
		ActiveWallPoint = WallHit.ImpactPoint;

		const FVector SnappedLoc(
			WallHit.ImpactPoint.X + ActiveWallNormal.X * WallOffsetFromSurface,
			WallHit.ImpactPoint.Y + ActiveWallNormal.Y * WallOffsetFromSurface,
			DesiredLoc.Z);

		OwnerChar->SetActorLocation(FMath::VInterpTo(CurLoc, SnappedLoc, DeltaTime, 16.f), true);

		// Check if we slid directly onto a downspout!
		int32 NearbyDS = INDEX_NONE;
		if (FMath::Abs(RightInput) > 0.5f && FindNearestDownspout(SnappedLoc, -ActiveWallNormal, 42.f, NearbyDS))
		{
			EnterDownspoutClimb(NearbyDS);
			return;
		}
	}
	else if (FMath::Abs(RightInput) > 0.5f && World)
	{
		// 90-degree outer corner wrapping!
		// Step past the corner along RightDir, then push inward (-ActiveWallNormal) and trace back toward the building (-RightDir * RightInput)
		const FVector CornerProbeStart = CurLoc + RightDir * (RightInput * (WallOffsetFromSurface + 32.f)) - ActiveWallNormal * (WallOffsetFromSurface + 26.f);
		const FVector CornerTraceDir = -RightDir * RightInput;
		FHitResult CornerHit;
		if (TraceFacade(CornerProbeStart, CornerTraceDir, 115.f, CornerHit))
		{
			ActiveWallNormal = FVector(CornerHit.ImpactNormal.X, CornerHit.ImpactNormal.Y, 0.f).GetSafeNormal();
			ActiveWallPoint = CornerHit.ImpactPoint;
			const FVector CornerSnap(
				CornerHit.ImpactPoint.X + ActiveWallNormal.X * WallOffsetFromSurface,
				CornerHit.ImpactPoint.Y + ActiveWallNormal.Y * WallOffsetFromSurface,
				CurLoc.Z);
			OwnerChar->SetActorLocation(FMath::VInterpTo(CurLoc, CornerSnap, DeltaTime, 14.f), true);
		}
	}

	const FRotator TargetRot(0.f, (-ActiveWallNormal).Rotation().Yaw, 0.f);
	OwnerChar->SetActorRotation(FMath::RInterpTo(OwnerChar->GetActorRotation(), TargetRot, DeltaTime, 14.f));

	MoveComp->Velocity = MoveDir * Speed;
	const float InputMag = FMath::Clamp(FMath::Abs(UpInput) + FMath::Abs(RightInput), 0.f, 1.f);
	UpdateProceduralVisuals(DeltaTime, InputMag * (bFast ? 1.35f : 1.0f), false);
}

void USektorCTraversalComponent::UpdateWaterDetection(float DeltaTime)
{
	if (!OwnerChar.IsValid() || !MoveComp.IsValid())
	{
		return;
	}

	const FVector Loc = OwnerChar->GetActorLocation();
	float SurfaceZ = DefaultWaterSurfaceZ;
	const bool bInWaterZone = QueryWaterAtLocation(Loc, SurfaceZ);

	if (SwimState == ESektorCSwimState::None)
	{
		// Enter swimming once chest-deep in Schlossteich (capsule center below water surface - 22cm)
		if (bInWaterZone && Loc.Z < SurfaceZ - 22.f)
		{
			if (ClimbMode != ESektorCClimbMode::None)
			{
				StopClimbing(false);
			}
			EnterWater(SurfaceZ);
		}
	}
	else if (SwimState == ESektorCSwimState::Surface || SwimState == ESektorCSwimState::Underwater)
	{
		ActiveWaterSurfaceZ = SurfaceZ;

		// Left the water zone horizontally or walked onto shallow shore
		if (!bInWaterZone || Loc.Z > SurfaceZ + 35.f)
		{
			ExitWaterToWalking();
			return;
		}

		// Check if standing in shallow water near shore (< 45cm deep) while on surface
		if (SwimState == ESektorCSwimState::Surface)
		{
			if (UWorld* World = GetWorld())
			{
				const float HalfHeight = OwnerChar->GetCapsuleComponent() ? OwnerChar->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 88.f;
				FCollisionQueryParams Params(SCENE_QUERY_STAT(SektorCShallowWater), false, OwnerChar.Get());
				FHitResult FloorHit;
				if (World->LineTraceSingleByChannel(FloorHit, Loc, Loc - FVector(0.f, 0.f, HalfHeight + 12.f), ECC_Visibility, Params))
				{
					if (FloorHit.ImpactPoint.Z > SurfaceZ - 55.f)
					{
						ExitWaterToWalking();
					}
				}
			}
		}
	}
}

void USektorCTraversalComponent::EnterWater(float WaterSurfaceZ)
{
	ActiveWaterSurfaceZ = WaterSurfaceZ;
	SwimState = ESektorCSwimState::Surface;
	SwimTime = 0.f;

	if (MoveComp.IsValid())
	{
		MoveComp->SetMovementMode(MOVE_Swimming);
		MoveComp->MaxSwimSpeed = SwimSpeed;
		MoveComp->BrakingDecelerationSwimming = 300.f;
		MoveComp->bOrientRotationToMovement = false;
	}
	SetMoveInputSuppressed(true);
}

void USektorCTraversalComponent::ExitWaterToWalking()
{
	SwimState = ESektorCSwimState::None;
	SetMoveInputSuppressed(false);
	ResetProceduralVisuals();

	if (MoveComp.IsValid())
	{
		MoveComp->bOrientRotationToMovement = bSavedOrientRotToMove;
		MoveComp->SetMovementMode(MOVE_Walking);
	}
}

bool USektorCTraversalComponent::TryWaterShoreMantle(APlayerController* PC)
{
	UWorld* World = GetWorld();
	if (!World || !OwnerChar.IsValid())
	{
		return false;
	}

	const FVector Loc = OwnerChar->GetActorLocation();
	FVector Forward = OwnerChar->GetActorForwardVector().GetSafeNormal2D();
	if (PC)
	{
		Forward = FRotationMatrix(FRotator(0.f, PC->GetControlRotation().Yaw, 0.f)).GetUnitAxis(EAxis::X);
	}
	const float HalfHeight = OwnerChar->GetCapsuleComponent() ? OwnerChar->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 88.f;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(SektorCWaterExit), false, OwnerChar.Get());

	// Probe ahead at 75cm and 120cm for dry shore or embankment wall top above waterline
	const float ProbeDists[2] = { 80.f, 130.f };
	for (float Dist : ProbeDists)
	{
		const FVector DownStart = Loc + Forward * Dist + FVector(0.f, 0.f, 185.f);
		const FVector DownEnd = DownStart - FVector(0.f, 0.f, 240.f);
		FHitResult ShoreHit;
		if (World->LineTraceSingleByChannel(ShoreHit, DownStart, DownEnd, ECC_Visibility, Params))
		{
			if (ShoreHit.ImpactNormal.Z > 0.60f && ShoreHit.ImpactPoint.Z >= ActiveWaterSurfaceZ - 20.f)
			{
				const FVector ExitTarget = ShoreHit.ImpactPoint + FVector(0.f, 0.f, HalfHeight + 8.f);
				StartMantle(ExitTarget, true);
				return true;
			}
		}
	}

	return false;
}

void USektorCTraversalComponent::TickSwimming(float DeltaTime, APlayerController* PC)
{
	if (!OwnerChar.IsValid() || !MoveComp.IsValid())
	{
		return;
	}

	SwimTime += DeltaTime;

	const float FwdInput = (PC->IsInputKeyDown(EKeys::W) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::S) ? 1.f : 0.f);
	const float RightInput = (PC->IsInputKeyDown(EKeys::D) ? 1.f : 0.f) - (PC->IsInputKeyDown(EKeys::A) ? 1.f : 0.f);
	const bool bFast = PC->IsInputKeyDown(EKeys::LeftShift);
	const bool bDiveHeld = PC->IsInputKeyDown(EKeys::C) || PC->IsInputKeyDown(EKeys::LeftControl);
	const bool bAscendHeld = PC->IsInputKeyDown(EKeys::SpaceBar);

	const float TargetSpeed = bFast ? SwimFastSpeed : SwimSpeed;
	MoveComp->MaxSwimSpeed = TargetSpeed;

	const FRotator CtrlRot = PC->GetControlRotation();
	const FVector CurLoc = OwnerChar->GetActorLocation();

	if (SwimState == ESektorCSwimState::Surface)
	{
		if (bDiveHeld)
		{
			SwimState = ESektorCSwimState::Underwater;
		}
		else
		{
			const FVector Fwd2D = FRotationMatrix(FRotator(0.f, CtrlRot.Yaw, 0.f)).GetUnitAxis(EAxis::X);
			const FVector Right2D = FRotationMatrix(FRotator(0.f, CtrlRot.Yaw, 0.f)).GetUnitAxis(EAxis::Y);
			FVector MoveDir = Fwd2D * FwdInput + Right2D * RightInput;
			const float InputMag = FMath::Clamp(MoveDir.Size(), 0.f, 1.f);
			if (InputMag > 0.01f)
			{
				MoveDir.Normalize();
				const FRotator TargetYawRot(0.f, MoveDir.Rotation().Yaw, 0.f);
				OwnerChar->SetActorRotation(FMath::RInterpTo(OwnerChar->GetActorRotation(), TargetYawRot, DeltaTime, 8.f));
			}

			// Surface buoyancy with gentle wave bobbing
			const float WaveBob = FMath::Sin(SwimTime * 2.4f) * 3.5f;
			const float TargetZ = ActiveWaterSurfaceZ - SurfaceFloatOffsetZ + WaveBob;
			const float BuoyancyVelZ = (TargetZ - CurLoc.Z) * 6.5f;

			const FVector DesiredVel(MoveDir.X * TargetSpeed * InputMag, MoveDir.Y * TargetSpeed * InputMag, FMath::Clamp(BuoyancyVelZ, -180.f, 180.f));
			MoveComp->Velocity = FMath::VInterpTo(MoveComp->Velocity, DesiredVel, DeltaTime, 6.f);
			OwnerChar->SetActorLocation(CurLoc + MoveComp->Velocity * DeltaTime, true);

			UpdateProceduralVisuals(DeltaTime, InputMag * (bFast ? 1.4f : 1.0f), true);
			return;
		}
	}

	// Underwater 3D swimming
	if (SwimState == ESektorCSwimState::Underwater)
	{
		const FVector CamFwd = CtrlRot.Vector();
		const FVector CamRight = FRotationMatrix(CtrlRot).GetUnitAxis(EAxis::Y);
		FVector MoveDir = CamFwd * FwdInput + CamRight * RightInput;

		float VerticalBias = 22.f; // subtle natural upward buoyancy when idle
		if (bAscendHeld)
		{
			VerticalBias = UnderwaterAscendSpeed;
		}
		else if (bDiveHeld)
		{
			VerticalBias = -UnderwaterDiveSpeed;
		}

		const float InputMag = FMath::Clamp(MoveDir.Size(), 0.f, 1.f);
		if (InputMag > 0.01f)
		{
			MoveDir.Normalize();
			const FRotator TargetRot(0.f, MoveDir.Rotation().Yaw, 0.f);
			OwnerChar->SetActorRotation(FMath::RInterpTo(OwnerChar->GetActorRotation(), TargetRot, DeltaTime, 7.f));
		}

		const float UnderSpeed = bFast ? (SwimFastSpeed * 0.85f) : (SwimSpeed * 0.90f);
		FVector DesiredVel = MoveDir * (UnderSpeed * InputMag);
		DesiredVel.Z += VerticalBias;

		MoveComp->Velocity = FMath::VInterpTo(MoveComp->Velocity, DesiredVel, DeltaTime, 5.f);
		const FVector NextLoc = CurLoc + MoveComp->Velocity * DeltaTime;
		OwnerChar->SetActorLocation(NextLoc, true);

		// Return smoothly to Surface state once back near the waterline
		if (NextLoc.Z >= ActiveWaterSurfaceZ - SurfaceFloatOffsetZ - 6.f && !bDiveHeld)
		{
			SwimState = ESektorCSwimState::Surface;
		}

		UpdateProceduralVisuals(DeltaTime, FMath::Max(InputMag, (bAscendHeld || bDiveHeld) ? 0.6f : 0.1f), true);
	}
}

void USektorCTraversalComponent::UpdateProceduralVisuals(float DeltaTime, float SpeedRatio, bool bIsSwim)
{
	if (!OwnerChar.IsValid() || !bSavedMeshRelTransform)
	{
		return;
	}

	USkeletalMeshComponent* Mesh = OwnerChar->GetMesh();
	if (!Mesh)
	{
		return;
	}

	ClimbAnimPhase += DeltaTime * (bIsSwim ? (4.5f + SpeedRatio * 3.5f) : (6.5f * SpeedRatio));

	FRotator TargetRot = SavedMeshRelRot;
	FVector TargetLoc = SavedMeshRelLoc;

	if (bIsSwim)
	{
		// Subtle horizontal swimming pitch + gentle crawl roll
		const float PitchTilt = (SwimState == ESektorCSwimState::Underwater) ? -38.f : -28.f * FMath::Clamp(SpeedRatio, 0.2f, 1.f);
		const float CrawlRoll = FMath::Sin(ClimbAnimPhase) * 9.f * FMath::Clamp(SpeedRatio, 0.15f, 1.f);
		TargetRot.Roll += PitchTilt; // UE Mannequin mesh is rotated -90 deg Yaw, so Roll tilts forward!
		TargetRot.Pitch += CrawlRoll;
	}
	else
	{
		// Rhythmic hand-over-hand climbing sway & vertical bob
		const float Sway = FMath::Sin(ClimbAnimPhase) * 6.5f * FMath::Clamp(SpeedRatio, 0.f, 1.f);
		const float Bob = FMath::Abs(FMath::Cos(ClimbAnimPhase)) * 5.0f * FMath::Clamp(SpeedRatio, 0.f, 1.f);
		TargetRot.Pitch += Sway;
		TargetLoc.Z += Bob;
	}

	Mesh->SetRelativeRotation(FMath::RInterpTo(Mesh->GetRelativeRotation(), TargetRot, DeltaTime, 10.f));
	Mesh->SetRelativeLocation(FMath::VInterpTo(Mesh->GetRelativeLocation(), TargetLoc, DeltaTime, 10.f));
}

void USektorCTraversalComponent::ResetProceduralVisuals()
{
	if (!OwnerChar.IsValid() || !bSavedMeshRelTransform)
	{
		return;
	}
	if (USkeletalMeshComponent* Mesh = OwnerChar->GetMesh())
	{
		Mesh->SetRelativeLocation(SavedMeshRelLoc);
		Mesh->SetRelativeRotation(SavedMeshRelRot);
	}
}

FString USektorCTraversalComponent::GetHUDHintText() const
{
	if (ClimbMode == ESektorCClimbMode::Downspout)
	{
		return TEXT("Klettern (Fallrohr): WASD Bewegen · Shift Schnell · Leertaste Hochziehen/Absprung · C/Strg Loslassen");
	}
	if (ClimbMode == ESektorCClimbMode::FacadeWindow)
	{
		return TEXT("Klettern (Fenster / Fassade): WASD Bewegen · Shift Schnell · Leertaste Hochziehen/Absprung · C/Strg Loslassen");
	}
	if (SwimState == ESektorCSwimState::Surface || SwimState == ESektorCSwimState::Underwater)
	{
		return TEXT("Schwimmen: WASD Schwimmen · Shift Kraulen · Leertaste Auftauchen/Ufer · C/Strg Tauchen");
	}
	if (bCanGrabDownspout)
	{
		return TEXT("[F / Leertaste] Am Fallrohr klettern");
	}
	if (bCanGrabFacade)
	{
		return TEXT("[F / Leertaste] An Fenster/Fassade klettern");
	}
	return FString();
}
