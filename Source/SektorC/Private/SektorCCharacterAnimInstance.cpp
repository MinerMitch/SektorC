#include "SektorCCharacterAnimInstance.h"

#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

USektorCCharacterAnimInstance::USektorCCharacterAnimInstance()
{
	RootMotionMode = ERootMotionMode::NoRootMotionExtraction;
}

void USektorCCharacterAnimInstance::NativeInitializeAnimation()
{
	Super::NativeInitializeAnimation();

	CachedCharacter = Cast<ACharacter>(TryGetPawnOwner());
	CachedMovement = CachedCharacter ? CachedCharacter->GetCharacterMovement() : nullptr;
	ResetIKTargets();
}

void USektorCCharacterAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
	Super::NativeUpdateAnimation(DeltaSeconds);

	if (!CachedCharacter)
	{
		CachedCharacter = Cast<ACharacter>(TryGetPawnOwner());
		CachedMovement = CachedCharacter ? CachedCharacter->GetCharacterMovement() : nullptr;
	}

	if (!CachedCharacter || !CachedMovement)
	{
		GroundSpeed = 0.f;
		Direction = 0.f;
		bShouldMove = false;
		bIsFalling = false;
		LocomotionPlayRate = 1.f;
		FootIKAlpha = FMath::FInterpTo(FootIKAlpha, 0.f, DeltaSeconds, IKAlphaInterpSpeed);
		ResetIKTargets();
		return;
	}

	UpdateLocomotion(DeltaSeconds);
	UpdateFootIK(DeltaSeconds);
}

void USektorCCharacterAnimInstance::ResetIKTargets()
{
	PelvisOffset = FVector::ZeroVector;
	LeftFootEffector = FVector::ZeroVector;
	RightFootEffector = FVector::ZeroVector;
	LeftJointTarget = FVector::ZeroVector;
	RightJointTarget = FVector::ZeroVector;
	LeftFootRotation = FRotator::ZeroRotator;
	RightFootRotation = FRotator::ZeroRotator;
	LeftFootOffsetZ = 0.f;
	RightFootOffsetZ = 0.f;
	CurrentPelvisOffsetZ = 0.f;
	CurrentLeftFootRotation = FRotator::ZeroRotator;
	CurrentRightFootRotation = FRotator::ZeroRotator;
}

void USektorCCharacterAnimInstance::UpdateLocomotion(float DeltaSeconds)
{
	const FVector Velocity = CachedMovement->Velocity;
	GroundSpeed = Velocity.Size2D();

	const FRotator ActorRotation = CachedCharacter->GetActorRotation();
	if (CachedMovement->bOrientRotationToMovement)
	{
		// Charakter dreht sich immer in Bewegungsrichtung: reine Forward-Locomotion.
		Direction = 0.f;
	}
	else
	{
		const FVector LocalVel = ActorRotation.UnrotateVector(Velocity);
		Direction = FMath::RadiansToDegrees(FMath::Atan2(LocalVel.Y, LocalVel.X));
	}

	bShouldMove = GroundSpeed > 5.f;
	bIsFalling = CachedMovement->IsFalling();

	// Samples im BlendSpace tragen RateScale. Innerhalb 0..850 bleibt PlayRate 1,
	// damit keine Doppel-Skalierung entsteht.
	LocomotionPlayRate = 1.f;
}

float USektorCCharacterAnimInstance::GetCapsuleBottomZ(const USkeletalMeshComponent* Mesh) const
{
	if (CachedCharacter)
	{
		if (const UCapsuleComponent* Capsule = CachedCharacter->GetCapsuleComponent())
		{
			return CachedCharacter->GetActorLocation().Z - Capsule->GetScaledCapsuleHalfHeight();
		}
	}

	return Mesh ? Mesh->GetComponentLocation().Z : 0.f;
}

bool USektorCCharacterAnimInstance::TraceFoot(const USkeletalMeshComponent* Mesh, FName FootBone, float CapsuleBottomZ, FHitResult& OutHit) const
{
	if (!Mesh || !CachedCharacter || FootBone.IsNone() || Mesh->GetBoneIndex(FootBone) == INDEX_NONE)
	{
		return false;
	}

	UWorld* World = Mesh->GetWorld();
	if (!World)
	{
		return false;
	}

	const FVector FootLocation = Mesh->GetSocketLocation(FootBone);
	const FVector Start(FootLocation.X, FootLocation.Y, CapsuleBottomZ + TraceUpCm);
	const FVector End(FootLocation.X, FootLocation.Y, CapsuleBottomZ - TraceDownCm);

	FCollisionQueryParams Params(SCENE_QUERY_STAT(SektorCFootIK), false, CachedCharacter);
	Params.bReturnPhysicalMaterial = false;
	Params.AddIgnoredActor(CachedCharacter);

	return World->LineTraceSingleByChannel(OutHit, Start, End, ECC_Visibility, Params) && OutHit.bBlockingHit;
}

FRotator USektorCCharacterAnimInstance::MakeFootRotation(const FVector& GroundNormal, const FTransform& MeshTransform) const
{
	const FVector LocalNormal = MeshTransform.InverseTransformVectorNoScale(GroundNormal).GetSafeNormal();
	if (LocalNormal.IsNearlyZero())
	{
		return FRotator::ZeroRotator;
	}

	const float Pitch = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(-LocalNormal.X, LocalNormal.Z)), -MaxFootPitchDeg, MaxFootPitchDeg);
	const float Roll = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(LocalNormal.Y, LocalNormal.Z)), -MaxFootRollDeg, MaxFootRollDeg);
	return FRotator(Pitch, 0.f, Roll);
}

void USektorCCharacterAnimInstance::UpdateFootIK(float DeltaSeconds)
{
	USkeletalMeshComponent* Mesh = GetOwningComponent();
	const bool bBonesValid = Mesh
		&& Mesh->GetBoneIndex(LeftFootBone) != INDEX_NONE
		&& Mesh->GetBoneIndex(RightFootBone) != INDEX_NONE
		&& Mesh->GetBoneIndex(PelvisBone) != INDEX_NONE
		&& Mesh->GetBoneIndex(LeftCalfBone) != INDEX_NONE
		&& Mesh->GetBoneIndex(RightCalfBone) != INDEX_NONE;

	const float TargetAlpha = (!bIsFalling && GroundSpeed <= 10.f && bBonesValid && bEnableFootIK) ? 1.f : 0.f;
	FootIKAlpha = FMath::FInterpTo(FootIKAlpha, TargetAlpha, DeltaSeconds, IKAlphaInterpSpeed);

	if (!bBonesValid || FootIKAlpha <= KINDA_SMALL_NUMBER)
	{
		LeftFootOffsetZ = FMath::FInterpTo(LeftFootOffsetZ, 0.f, DeltaSeconds, IKInterpSpeed);
		RightFootOffsetZ = FMath::FInterpTo(RightFootOffsetZ, 0.f, DeltaSeconds, IKInterpSpeed);
		CurrentPelvisOffsetZ = FMath::FInterpTo(CurrentPelvisOffsetZ, 0.f, DeltaSeconds, IKInterpSpeed);
		CurrentLeftFootRotation = FRotator::ZeroRotator;
		CurrentRightFootRotation = FRotator::ZeroRotator;
		PelvisOffset = FVector(0.f, 0.f, CurrentPelvisOffsetZ);
		LeftFootRotation = FRotator::ZeroRotator;
		RightFootRotation = FRotator::ZeroRotator;
		if (Mesh)
		{
			LeftFootEffector = Mesh->GetSocketLocation(LeftFootBone);
			RightFootEffector = Mesh->GetSocketLocation(RightFootBone);
			LeftJointTarget = Mesh->GetSocketLocation(LeftCalfBone);
			RightJointTarget = Mesh->GetSocketLocation(RightCalfBone);
		}
		return;
	}

	const float CapsuleBottomZ = GetCapsuleBottomZ(Mesh);
	const FVector LeftFootWS = Mesh->GetSocketLocation(LeftFootBone);
	const FVector RightFootWS = Mesh->GetSocketLocation(RightFootBone);

	float TargetLeftOffset = 0.f;
	float TargetRightOffset = 0.f;

	FHitResult LeftHit;
	if (TraceFoot(Mesh, LeftFootBone, CapsuleBottomZ, LeftHit))
	{
		TargetLeftOffset = FMath::Clamp(LeftHit.ImpactPoint.Z - CapsuleBottomZ, -18.f, 10.f);
	}

	FHitResult RightHit;
	if (TraceFoot(Mesh, RightFootBone, CapsuleBottomZ, RightHit))
	{
		TargetRightOffset = FMath::Clamp(RightHit.ImpactPoint.Z - CapsuleBottomZ, -18.f, 10.f);
	}

	LeftFootOffsetZ = FMath::FInterpTo(LeftFootOffsetZ, TargetLeftOffset, DeltaSeconds, IKInterpSpeed);
	RightFootOffsetZ = FMath::FInterpTo(RightFootOffsetZ, TargetRightOffset, DeltaSeconds, IKInterpSpeed);

	const float TargetPelvis = FMath::Clamp(FMath::Min(LeftFootOffsetZ, RightFootOffsetZ), -16.f, 6.f);
	CurrentPelvisOffsetZ = FMath::FInterpTo(CurrentPelvisOffsetZ, TargetPelvis, DeltaSeconds, IKInterpSpeed);
	CurrentLeftFootRotation = FRotator::ZeroRotator;
	CurrentRightFootRotation = FRotator::ZeroRotator;

	PelvisOffset = FVector(0.f, 0.f, CurrentPelvisOffsetZ);
	LeftFootRotation = FRotator::ZeroRotator;
	RightFootRotation = FRotator::ZeroRotator;

	const float LeftFootAdjust = LeftFootOffsetZ - CurrentPelvisOffsetZ;
	const float RightFootAdjust = RightFootOffsetZ - CurrentPelvisOffsetZ;
	LeftFootEffector = FVector(LeftFootWS.X, LeftFootWS.Y, CapsuleBottomZ + FootBoneHeightCm + LeftFootAdjust);
	RightFootEffector = FVector(RightFootWS.X, RightFootWS.Y, CapsuleBottomZ + FootBoneHeightCm + RightFootAdjust);

	const FVector Forward = CachedCharacter->GetActorForwardVector();
	LeftJointTarget = Mesh->GetSocketLocation(LeftCalfBone) + Forward * 35.f;
	RightJointTarget = Mesh->GetSocketLocation(RightCalfBone) + Forward * 35.f;
}
