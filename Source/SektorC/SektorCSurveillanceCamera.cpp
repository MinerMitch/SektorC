#include "SektorCSurveillanceCamera.h"

#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "DrawDebugHelpers.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "SektorCSurveillanceSubsystem.h"
#include "UObject/ConstructorHelpers.h"

#include "HAL/IConsoleManager.h"
// GE65: story missions (Camila/Kaestner) switch -> console var sc.StoryMissions (0=aus, 1=an)
static bool SC_StoryOn_SektorCSurveillanceCamera()
{
	static IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("sc.StoryMissions"));
	return V && V->GetInt() != 0;
}


ASektorCSurveillanceCamera::ASektorCSurveillanceCamera()
{
	PrimaryActorTick.bCanEverTick = true;

	RootComp = CreateDefaultSubobject<USceneComponent>(TEXT("RootComp"));
	SetRootComponent(RootComp);

	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CylinderMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> BasicMat(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));

	// Wall/pole mounting arm
	MountArmMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("MountArmMesh"));
	MountArmMesh->SetupAttachment(RootComp);
	if (CubeMesh.Succeeded()) MountArmMesh->SetStaticMesh(CubeMesh.Object);
	if (BasicMat.Succeeded()) MountArmMesh->SetMaterial(0, BasicMat.Object);
	MountArmMesh->SetRelativeLocation(FVector(18.f, 0.f, 0.f));
	MountArmMesh->SetRelativeScale3D(FVector(0.45f, 0.12f, 0.12f));
	MountArmMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	// Swiveling camera head pivot
	CameraHeadPivot = CreateDefaultSubobject<USceneComponent>(TEXT("CameraHeadPivot"));
	CameraHeadPivot->SetupAttachment(RootComp);
	CameraHeadPivot->SetRelativeLocation(FVector(42.f, 0.f, -6.f));

	// Camera housing
	HousingMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("HousingMesh"));
	HousingMesh->SetupAttachment(CameraHeadPivot);
	if (CubeMesh.Succeeded()) HousingMesh->SetStaticMesh(CubeMesh.Object);
	if (BasicMat.Succeeded()) HousingMesh->SetMaterial(0, BasicMat.Object);
	HousingMesh->SetRelativeLocation(FVector(14.f, 0.f, 0.f));
	HousingMesh->SetRelativeScale3D(FVector(0.50f, 0.24f, 0.22f));
	HousingMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	// Lens barrel pointing along +X
	LensMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LensMesh"));
	LensMesh->SetupAttachment(CameraHeadPivot);
	if (CylinderMesh.Succeeded()) LensMesh->SetStaticMesh(CylinderMesh.Object);
	if (BasicMat.Succeeded()) LensMesh->SetMaterial(0, BasicMat.Object);
	LensMesh->SetRelativeLocation(FVector(40.f, 0.f, -2.f));
	LensMesh->SetRelativeRotation(FRotator(90.f, 0.f, 0.f));
	LensMesh->SetRelativeScale3D(FVector(0.16f, 0.16f, 0.18f));
	LensMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	// Prominent status LED sphere
	StatusLedMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("StatusLedMesh"));
	StatusLedMesh->SetupAttachment(CameraHeadPivot);
	if (SphereMesh.Succeeded()) StatusLedMesh->SetStaticMesh(SphereMesh.Object);
	if (BasicMat.Succeeded()) StatusLedMesh->SetMaterial(0, BasicMat.Object);
	StatusLedMesh->SetRelativeLocation(FVector(36.f, 0.f, 13.f));
	StatusLedMesh->SetRelativeScale3D(FVector(0.14f, 0.14f, 0.14f));
	StatusLedMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ASektorCSurveillanceCamera::BeginPlay()
{
	Super::BeginPlay();

	if (!SC_StoryOn_SektorCSurveillanceCamera()) // GE65 Standby: Actor bleibt im Level, ist aber unsichtbar, ohne Kollision und ohne Tick
	{
		SetActorHiddenInGame(true);
		SetActorEnableCollision(false);
		SetActorTickEnabled(false);
		return;
	}

	// Desynchronize sweep phase across cameras
	SweepTime = FMath::FRandRange(0.f, 10.f);

	if (HousingMesh)
	{
		HousingMaterialDyn = HousingMesh->CreateAndSetMaterialInstanceDynamic(0);
		if (HousingMaterialDyn)
		{
			HousingMaterialDyn->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.12f, 0.13f, 0.15f, 1.f));
		}
	}
	if (MountArmMesh)
	{
		if (UMaterialInstanceDynamic* ArmMat = MountArmMesh->CreateAndSetMaterialInstanceDynamic(0))
		{
			ArmMat->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.08f, 0.09f, 0.10f, 1.f));
		}
	}
	if (LensMesh)
	{
		if (UMaterialInstanceDynamic* LensMat = LensMesh->CreateAndSetMaterialInstanceDynamic(0))
		{
			LensMat->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.02f, 0.02f, 0.03f, 1.f));
		}
	}
	if (StatusLedMesh)
	{
		LedMaterialDyn = StatusLedMesh->CreateAndSetMaterialInstanceDynamic(0);
	}

	UpdateLedColor();

	if (UWorld* World = GetWorld())
	{
		if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
		{
			Sub->RegisterCamera(this);
		}
	}
}

void ASektorCSurveillanceCamera::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UWorld* World = GetWorld())
	{
		if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
		{
			Sub->UnregisterCamera(this);
		}
	}
	Super::EndPlay(EndPlayReason);
}

void ASektorCSurveillanceCamera::HackCamera(float DurationSeconds)
{
	CameraState = ESektorCCameraState::Hacked;
	HackTimeRemaining = FMath::Max(1.f, DurationSeconds);
	LocalAlert = 0.f;
	UpdateLedColor();
}

void ASektorCSurveillanceCamera::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>();
	APlayerController* PC = World->GetFirstPlayerController();
	APawn* PlayerPawn = PC ? PC->GetPawn() : nullptr;

	// 1) Handle Hacked state
	if (CameraState == ESektorCCameraState::Hacked)
	{
		HackTimeRemaining -= DeltaTime;
		// Tilt camera head upward / blinded
		if (CameraHeadPivot)
		{
			const FRotator CurrentRot = CameraHeadPivot->GetRelativeRotation();
			const FRotator BlindRot(26.f, CurrentRot.Yaw, 0.f);
			CameraHeadPivot->SetRelativeRotation(FMath::RInterpTo(CurrentRot, BlindRot, DeltaTime, 3.5f));
		}

		if (HackTimeRemaining <= 0.f)
		{
			CameraState = ESektorCCameraState::Normal;
			UpdateLedColor();
		}
	}
	else
	{
		// 2) Sweep camera head smoothly
		const float AngularSpeedRad = FMath::DegreesToRadians(FMath::Max(1.f, SweepSpeedDegPerSec)) / FMath::Max(10.f, SweepHalfAngleDeg) * 45.f;
		SweepTime += DeltaTime * AngularSpeedRad;
		const float CurrentYaw = FMath::Sin(SweepTime) * SweepHalfAngleDeg;

		if (CameraHeadPivot)
		{
			CameraHeadPivot->SetRelativeRotation(FRotator(PitchDownDeg, CurrentYaw, 0.f));
		}

		// 3) Check line-of-sight detection against PlayerPawn (on foot or in vehicle)
		bool bSeesPlayer = false;
		if (PlayerPawn && CameraHeadPivot)
		{
			const FVector Origin = LensMesh ? LensMesh->GetComponentLocation() : CameraHeadPivot->GetComponentLocation();
			const FVector Forward = CameraHeadPivot->GetForwardVector();
			const FVector TargetLoc = PlayerPawn->GetActorLocation() + FVector(0.f, 0.f, 55.f);
			const FVector ToPlayer = TargetLoc - Origin;
			const float Dist = ToPlayer.Size();

			if (Dist <= DetectionRange && Dist > 20.f)
			{
				const float CosHalf = FMath::Cos(FMath::DegreesToRadians(DetectionHalfAngleDeg));
				const float Dot = FVector::DotProduct(Forward, ToPlayer / Dist);
				if (Dot >= CosHalf)
				{
					FHitResult Hit;
					FCollisionQueryParams Params(SCENE_QUERY_STAT(CameraLOS), false, this);
					const bool bHit = World->LineTraceSingleByChannel(Hit, Origin, TargetLoc, ECC_Visibility, Params);
					if (!bHit || Hit.GetActor() == PlayerPawn || (Hit.GetActor() && Hit.GetActor()->IsOwnedBy(PlayerPawn)))
					{
						bSeesPlayer = true;
					}
				}
			}
		}

		const ESektorCCameraState PrevState = CameraState;
		if (bSeesPlayer)
		{
			const float Mult = Sub ? Sub->GetPlayerSuspicionMultiplier(PlayerPawn) : 1.f;
			LocalAlert = FMath::Clamp(LocalAlert + DeltaTime * 0.65f * Mult, 0.f, 1.f);
			if (Sub)
			{
				Sub->NotifyCameraAlerting();
			}

			if (LocalAlert >= 0.85f)
			{
				CameraState = ESektorCCameraState::Alarm;
				if (Sub)
				{
					AlarmReportAccumulator += DeltaTime;
					Sub->AddSuspicion(SuspicionRatePerSecond * Mult * DeltaTime, CameraZoneName, GetActorLocation());
					Sub->ModifySocialScore(-2.5f * DeltaTime);
					if (AlarmReportAccumulator >= 2.5f)
					{
						AlarmReportAccumulator = 0.f;
						Sub->PushHudAlert(
							FString::Printf(TEXT("KAMERA-ALARM (%s): Erfasst! [T] Schattenprotokoll nutzen oder Deckung suchen!"), *CameraZoneName),
							FLinearColor(0.96f, 0.20f, 0.16f, 1.f),
							2.8f);
					}
				}
			}
			else
			{
				CameraState = ESektorCCameraState::Alert;
			}
		}
		else
		{
			LocalAlert = FMath::Max(0.f, LocalAlert - DeltaTime * 0.40f);
			AlarmReportAccumulator = 0.f;
			CameraState = (LocalAlert > 0.15f) ? ESektorCCameraState::Alert : ESektorCCameraState::Normal;
		}

		if (CameraState != PrevState)
		{
			UpdateLedColor();
		}
	}

	// 4) Render 3D vision cone when Shadow Protocol overlay is active OR player is nearby
	if (CameraHeadPivot && PlayerPawn)
	{
		const bool bOverlay = Sub && Sub->IsShadowProtocolOverlayActive();
		const float DistToPlayer = FVector::Dist(GetActorLocation(), PlayerPawn->GetActorLocation());
		if (bOverlay || DistToPlayer <= ConePreviewDistance)
		{
			const FVector Origin = LensMesh ? LensMesh->GetComponentLocation() : CameraHeadPivot->GetComponentLocation();
			DrawVisionCone(Origin, CameraHeadPivot->GetForwardVector());
		}
	}
}

void ASektorCSurveillanceCamera::UpdateLedColor()
{
	if (!LedMaterialDyn)
	{
		return;
	}

	FLinearColor Color(0.10f, 0.92f, 0.25f, 1.f); // Normal: Green
	switch (CameraState)
	{
	case ESektorCCameraState::Alert:
		Color = FLinearColor(0.98f, 0.78f, 0.10f, 1.f); // Yellow
		break;
	case ESektorCCameraState::Alarm:
		Color = FLinearColor(1.0f, 0.10f, 0.08f, 1.f); // Red
		break;
	case ESektorCCameraState::Hacked:
		Color = FLinearColor(0.10f, 0.88f, 1.0f, 1.f); // Cyan
		break;
	default:
		break;
	}

	LedMaterialDyn->SetVectorParameterValue(TEXT("Color"), Color);
}

void ASektorCSurveillanceCamera::DrawVisionCone(const FVector& Origin, const FVector& ForwardDir) const
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	FColor ConeColor(45, 220, 95, 160);
	switch (CameraState)
	{
	case ESektorCCameraState::Alert:  ConeColor = FColor(250, 200, 30, 200); break;
	case ESektorCCameraState::Alarm:  ConeColor = FColor(255, 45, 35, 230);  break;
	case ESektorCCameraState::Hacked: ConeColor = FColor(30, 225, 255, 140); break;
	default: break;
	}

	const float HalfRad = FMath::DegreesToRadians(DetectionHalfAngleDeg);
	const float ConeLen = (CameraState == ESektorCCameraState::Hacked) ? 450.f : DetectionRange;
	DrawDebugCone(World, Origin, ForwardDir, ConeLen, HalfRad, HalfRad, 10, ConeColor, false, -1.f, 0, 1.6f);
}
