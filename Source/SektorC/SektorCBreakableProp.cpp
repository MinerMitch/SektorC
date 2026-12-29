// Sektor C - Chemnitz Open World (UE 5.9)
// GTA-style breakable street prop (traffic lights & street signs).
#include "SektorCBreakableProp.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/Pawn.h"
#include "TimerManager.h"

ASektorCBreakableProp::ASektorCBreakableProp()
{
	PrimaryActorTick.bCanEverTick = false;

	PropMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("PropMesh"));
	SetRootComponent(PropMesh);

	// Movable so physics can be enabled dynamically on impact, but zero physics CPU cost while upright!
	PropMesh->SetMobility(EComponentMobility::Movable);
	PropMesh->SetSimulatePhysics(false);
	PropMesh->SetEnableGravity(false);
	PropMesh->SetNotifyRigidBodyCollision(true);
	PropMesh->SetGenerateOverlapEvents(false);
	PropMesh->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	PropMesh->SetLinearDamping(0.25f);
	PropMesh->SetAngularDamping(0.45f);
}

void ASektorCBreakableProp::BeginPlay()
{
	Super::BeginPlay();

	InitialTransform = GetActorTransform();

	if (PropMesh)
	{
		PropMesh->SetSimulatePhysics(false);
		PropMesh->SetEnableGravity(false);
		PropMesh->SetNotifyRigidBodyCollision(true);
		PropMesh->OnComponentHit.AddDynamic(this, &ASektorCBreakableProp::OnPropHit);
	}
}

void ASektorCBreakableProp::OnPropHit(
	UPrimitiveComponent* HitComp,
	AActor* OtherActor,
	UPrimitiveComponent* OtherComp,
	FVector NormalImpulse,
	const FHitResult& Hit)
{
	if (bIsKnockedDown || !OtherActor || OtherActor == this)
	{
		return;
	}

	// Determine impact velocity from hitting actor or component
	FVector ImpactVel = OtherActor->GetVelocity();
	if (ImpactVel.SizeSquared() < 100.0f && OtherComp)
	{
		ImpactVel = OtherComp->GetComponentVelocity();
	}

	const float ImpactSpeed = ImpactVel.Size();

	// Check if struck by a vehicle/pawn or any fast-moving actor above threshold
	const bool bIsVehicleOrPawn =
		OtherActor->IsA<APawn>() ||
		(OtherComp && OtherComp->GetCollisionObjectType() == ECC_Vehicle) ||
		OtherActor->GetClass()->GetName().Contains(TEXT("Vehicle")) ||
		OtherActor->GetClass()->GetName().Contains(TEXT("Auto"));

	if (ImpactSpeed >= BreakSpeedThresholdCmPerSec || (bIsVehicleOrPawn && ImpactSpeed >= BreakSpeedThresholdCmPerSec * 0.7f))
	{
		TriggerKnockdown(Hit.ImpactPoint, ImpactVel);
	}
}

void ASektorCBreakableProp::TriggerKnockdown(FVector HitLocation, FVector ImpactVelocity)
{
	if (bIsKnockedDown || !PropMesh)
	{
		return;
	}

	bIsKnockedDown = true;
	SleepRetryCount = 0;

	// Briefly disable vehicle collision so BP_Auto_Salzstrasse37 plows cleanly through without snagging!
	if (bDisableVehicleCollisionBrieflyAfterBreak && VehicleIgnoreDurationSeconds > 0.0f)
	{
		PropMesh->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Ignore);
		if (UWorld* World = GetWorld())
		{
			World->GetTimerManager().SetTimer(
				VehicleCollisionTimerHandle,
				this,
				&ASektorCBreakableProp::RestoreVehicleCollision,
				VehicleIgnoreDurationSeconds,
				false);
		}
	}

	// Enable Chaos physics simulation with configured mass
	PropMesh->SetSimulatePhysics(true);
	PropMesh->SetEnableGravity(true);
	PropMesh->SetMassOverrideInKg(NAME_None, FMath::Max(5.0f, PropMassKg), true);
	PropMesh->WakeAllRigidBodies();

	// Compute realistic forward + upward GTA knockdown impulse
	FVector PushDir = ImpactVelocity.GetSafeNormal();
	if (PushDir.IsNearlyZero())
	{
		PushDir = GetActorForwardVector();
	}

	const float ClampedSpeed = FMath::Clamp(ImpactVelocity.Size(), 350.0f, 1800.0f);
	const FVector VelChange = (PushDir * (ClampedSpeed * KnockdownImpulseScale * 0.55f)) + FVector(0.0f, 0.0f, UpwardPopImpulse);
	PropMesh->AddImpulse(VelChange, NAME_None, true);

	// Pitch forward along travel direction so the pole falls away from the car and tumbles
	const FVector SpinAxis = FVector::CrossProduct(FVector::UpVector, PushDir).GetSafeNormal();
	if (!SpinAxis.IsNearlyZero())
	{
		const float SpeedFactor = FMath::Clamp(ClampedSpeed / 700.0f, 0.65f, 1.85f);
		PropMesh->AddAngularImpulseInDegrees(SpinAxis * (AngularSpinImpulse * SpeedFactor), NAME_None, true);
	}

	// Schedule sleep check for optimal runtime performance
	if (UWorld* World = GetWorld())
	{
		if (SleepCheckDelaySeconds > 0.0f)
		{
			World->GetTimerManager().SetTimer(
				SleepTimerHandle,
				this,
				&ASektorCBreakableProp::TryPutToSleep,
				SleepCheckDelaySeconds,
				false);
		}

		if (AutoResetAfterSeconds > 0.0f)
		{
			World->GetTimerManager().SetTimer(
				ResetTimerHandle,
				this,
				&ASektorCBreakableProp::ResetProp,
				AutoResetAfterSeconds,
				false);
		}
	}
}

void ASektorCBreakableProp::RestoreVehicleCollision()
{
	if (PropMesh)
	{
		PropMesh->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	}
}

void ASektorCBreakableProp::TryPutToSleep()
{
	if (!PropMesh || !bIsKnockedDown)
	{
		return;
	}

	const float LinSpeed = PropMesh->GetPhysicsLinearVelocity().Size();
	const float AngSpeed = PropMesh->GetPhysicsAngularVelocityInDegrees().Size();

	if ((LinSpeed < 15.0f && AngSpeed < 15.0f) || SleepRetryCount >= 3)
	{
		PropMesh->PutRigidBodyToSleep();
		return;
	}

	SleepRetryCount++;
	if (UWorld* World = GetWorld())
	{
		World->GetTimerManager().SetTimer(
			SleepTimerHandle,
			this,
			&ASektorCBreakableProp::TryPutToSleep,
			2.0f,
			false);
	}
}

void ASektorCBreakableProp::ResetProp()
{
	if (!PropMesh)
	{
		return;
	}

	if (UWorld* World = GetWorld())
	{
		World->GetTimerManager().ClearTimer(VehicleCollisionTimerHandle);
		World->GetTimerManager().ClearTimer(SleepTimerHandle);
		World->GetTimerManager().ClearTimer(ResetTimerHandle);
	}

	bIsKnockedDown = false;
	SleepRetryCount = 0;

	PropMesh->SetSimulatePhysics(false);
	PropMesh->SetEnableGravity(false);
	PropMesh->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	SetActorTransform(InitialTransform, false, nullptr, ETeleportType::TeleportPhysics);
}
