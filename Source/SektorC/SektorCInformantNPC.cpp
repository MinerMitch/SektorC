#include "SektorCInformantNPC.h"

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
static bool SC_StoryOn_SektorCInformantNPC()
{
	static IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("sc.StoryMissions"));
	return V && V->GetInt() != 0;
}


ASektorCInformantNPC::ASektorCInformantNPC()
{
	PrimaryActorTick.bCanEverTick = true;

	RootComp = CreateDefaultSubobject<USceneComponent>(TEXT("RootComp"));
	SetRootComponent(RootComp);

	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> CylinderMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> BasicMat(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));

	// Legs / trousers (Z = 0..84 cm)
	LegsMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LegsMesh"));
	LegsMesh->SetupAttachment(RootComp);
	if (CylinderMesh.Succeeded()) LegsMesh->SetStaticMesh(CylinderMesh.Object);
	if (BasicMat.Succeeded()) LegsMesh->SetMaterial(0, BasicMat.Object);
	LegsMesh->SetRelativeLocation(FVector(0.f, 0.f, 42.f));
	LegsMesh->SetRelativeScale3D(FVector(0.30f, 0.36f, 0.84f));
	LegsMesh->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	LegsMesh->SetCollisionResponseToAllChannels(ECR_Ignore);
	LegsMesh->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);

	// Trenchcoat / Jacket torso (Z = 84..148 cm)
	CoatTorsoMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("CoatTorsoMesh"));
	CoatTorsoMesh->SetupAttachment(RootComp);
	if (CylinderMesh.Succeeded()) CoatTorsoMesh->SetStaticMesh(CylinderMesh.Object);
	if (BasicMat.Succeeded()) CoatTorsoMesh->SetMaterial(0, BasicMat.Object);
	CoatTorsoMesh->SetRelativeLocation(FVector(0.f, 0.f, 114.f));
	CoatTorsoMesh->SetRelativeScale3D(FVector(0.38f, 0.48f, 0.68f));
	CoatTorsoMesh->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	CoatTorsoMesh->SetCollisionResponseToAllChannels(ECR_Ignore);
	CoatTorsoMesh->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);

	// Head (Z = 152..176 cm)
	HeadMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("HeadMesh"));
	HeadMesh->SetupAttachment(RootComp);
	if (SphereMesh.Succeeded()) HeadMesh->SetStaticMesh(SphereMesh.Object);
	if (BasicMat.Succeeded()) HeadMesh->SetMaterial(0, BasicMat.Object);
	HeadMesh->SetRelativeLocation(FVector(0.f, 0.f, 163.f));
	HeadMesh->SetRelativeScale3D(FVector(0.24f, 0.24f, 0.26f));
	HeadMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	// Hat / Cap brim pointing forward (+X) so facing direction is always readable
	HatBrimMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("HatBrimMesh"));
	HatBrimMesh->SetupAttachment(RootComp);
	if (CubeMesh.Succeeded()) HatBrimMesh->SetStaticMesh(CubeMesh.Object);
	if (BasicMat.Succeeded()) HatBrimMesh->SetMaterial(0, BasicMat.Object);
	HatBrimMesh->SetRelativeLocation(FVector(9.f, 0.f, 173.f));
	HatBrimMesh->SetRelativeScale3D(FVector(0.26f, 0.28f, 0.05f));
	HatBrimMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	// Floating status diamond above head (Z = 215 cm)
	StatusMarkerMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("StatusMarkerMesh"));
	StatusMarkerMesh->SetupAttachment(RootComp);
	if (CubeMesh.Succeeded()) StatusMarkerMesh->SetStaticMesh(CubeMesh.Object);
	if (BasicMat.Succeeded()) StatusMarkerMesh->SetMaterial(0, BasicMat.Object);
	StatusMarkerMesh->SetRelativeLocation(FVector(0.f, 0.f, 212.f));
	StatusMarkerMesh->SetRelativeRotation(FRotator(45.f, 45.f, 0.f));
	StatusMarkerMesh->SetRelativeScale3D(FVector(0.14f, 0.14f, 0.14f));
	StatusMarkerMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ASektorCInformantNPC::BeginPlay()
{
	Super::BeginPlay();

	if (!SC_StoryOn_SektorCInformantNPC()) // GE65 Standby: Actor bleibt im Level, ist aber unsichtbar, ohne Kollision und ohne Tick
	{
		SetActorHiddenInGame(true);
		SetActorEnableCollision(false);
		SetActorTickEnabled(false);
		return;
	}

	HomeLocation = GetActorLocation();
	PatrolEndLocation = HomeLocation + PatrolOffset;

	ApplyRoleVisuals();

	if (UWorld* World = GetWorld())
	{
		if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
		{
			Sub->RegisterInformant(this);
		}
	}
}

void ASektorCInformantNPC::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (UWorld* World = GetWorld())
	{
		if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
		{
			Sub->UnregisterInformant(this);
		}
	}
	Super::EndPlay(EndPlayReason);
}

void ASektorCInformantNPC::ApplyRoleVisuals()
{
	if (LegsMesh)
	{
		if (UMaterialInstanceDynamic* Mat = LegsMesh->CreateAndSetMaterialInstanceDynamic(0))
		{
			Mat->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.08f, 0.08f, 0.10f, 1.f));
		}
	}
	if (HeadMesh)
	{
		if (UMaterialInstanceDynamic* Mat = HeadMesh->CreateAndSetMaterialInstanceDynamic(0))
		{
			Mat->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.74f, 0.62f, 0.54f, 1.f));
		}
	}
	if (HatBrimMesh)
	{
		if (UMaterialInstanceDynamic* Mat = HatBrimMesh->CreateAndSetMaterialInstanceDynamic(0))
		{
			const FLinearColor HatCol = (InformantRole == ESektorCInformantRole::Blockwart)
				? FLinearColor(0.12f, 0.10f, 0.10f, 1.f)
				: FLinearColor(0.18f, 0.17f, 0.15f, 1.f);
			Mat->SetVectorParameterValue(TEXT("Color"), HatCol);
		}
	}
	if (CoatTorsoMesh)
	{
		CoatMatDyn = CoatTorsoMesh->CreateAndSetMaterialInstanceDynamic(0);
		if (CoatMatDyn)
		{
			// Subtle Noir coat tones so civilians and informants aren't trivially obvious without the directional mic
			FLinearColor CoatColor(0.22f, 0.23f, 0.26f, 1.f);
			if (InformantRole == ESektorCInformantRole::Blockwart)
			{
				CoatColor = FLinearColor(0.15f, 0.14f, 0.16f, 1.f);
			}
			else if (InformantRole == ESektorCInformantRole::Spitzel)
			{
				CoatColor = FLinearColor(0.24f, 0.21f, 0.18f, 1.f);
			}
			CoatMatDyn->SetVectorParameterValue(TEXT("Color"), CoatColor);
		}
	}
	if (StatusMarkerMesh)
	{
		MarkerMatDyn = StatusMarkerMesh->CreateAndSetMaterialInstanceDynamic(0);
		StatusMarkerMesh->SetVisibility(false);
	}
}

FString ASektorCInformantNPC::GetRoleDisplayName() const
{
	switch (InformantRole)
	{
	case ESektorCInformantRole::Blockwart: return TEXT("Blockwart");
	case ESektorCInformantRole::Spitzel:   return TEXT("Spitzel");
	case ESektorCInformantRole::Civilian:  return TEXT("Nachbar");
	default:                               return TEXT("Unbekannt");
	}
}

float ASektorCInformantNPC::AdvanceDirectionalMicScan(float DeltaTime, float SignalStrength)
{
	if (bIsExposed || bIsVerifiedCivilian)
	{
		return 1.f;
	}

	const float RequiredSeconds = 2.4f;
	const float Rate = FMath::Clamp(SignalStrength, 0.25f, 1.f);
	MicScanAccum = FMath::Clamp(MicScanAccum + DeltaTime * Rate, 0.f, RequiredSeconds);

	if (MicScanAccum >= RequiredSeconds)
	{
		if (IsHostileRole())
		{
			bIsExposed = true;
			if (CoatMatDyn)
			{
				CoatMatDyn->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.55f, 0.11f, 0.10f, 1.f));
			}
		}
		else
		{
			bIsVerifiedCivilian = true;
		}

		if (UWorld* World = GetWorld())
		{
			if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
			{
				Sub->NotifyInformantExposed(this);
			}
		}
	}

	return MicScanAccum / RequiredSeconds;
}

FString ASektorCInformantNPC::GetInterceptedChatter() const
{
	if (!CustomInterceptedLine.IsEmpty())
	{
		return CustomInterceptedLine;
	}

	switch (InformantRole)
	{
	case ESektorCInformantRole::Blockwart:
		return TEXT("»... Blockwart Schloßberg an Kästners Stelle: Hausbuch geprüft, melde verdächtige Bewegung an der Salzstraße...«");
	case ESektorCInformantRole::Spitzel:
		return TEXT("»... Zivilposten meldet: Zielperson ohne Apparat-Ausweis im Viertel, halte Funkkontakt für Dr. Kästner...«");
	case ESektorCInformantRole::Civilian:
	default:
		return TEXT("»... Im Konsum gab's wieder nichts, und gestern lief nachts auf Kurzwelle aus Seebenisch brasilianische Musik...«");
	}
}

FString ASektorCInformantNPC::GetMicStatusLabel() const
{
	if (bIsExposed)
	{
		return FString::Printf(TEXT("ENTTARNT: %s (%s)"), *GetRoleDisplayName().ToUpper(), *Codename);
	}
	if (bIsVerifiedCivilian)
	{
		return FString::Printf(TEXT("HARMLOSER NACHBAR (%s)"), *Codename);
	}
	return FString::Printf(TEXT("ABHÖREN... (%s)"), *Codename);
}

void ASektorCInformantNPC::SetInformantRoleIndex(int32 RoleIndex)
{
	Modify();
	InformantRole = static_cast<ESektorCInformantRole>(FMath::Clamp(RoleIndex, 0, 2));
	ApplyRoleVisuals();
}

bool ASektorCInformantNPC::LureToFalseTrail(const FVector& TrailLocation, float DurationSeconds)
{
	if (!IsHostileRole())
	{
		return false;
	}

	const bool bWasReporting = (CurrentState == ESektorCInformantState::ReportingToBoss);
	CurrentState = ESektorCInformantState::DistractedByTrail;
	DistractionTarget = TrailLocation;
	DistractionTimeRemaining = DurationSeconds;
	LocalSuspicion = 0.f;
	ReportCountdown = 0.f;

	if (bWasReporting)
	{
		if (UWorld* World = GetWorld())
		{
			if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
			{
				Sub->PushHudAlert(
					FString::Printf(TEXT("FUNKMELDUNG ABGEBROCHEN: %s folgt der falschen Fährte!"), *Codename),
					FLinearColor(0.24f, 0.88f, 0.65f, 1.f),
					4.0f);
			}
		}
	}

	return true;
}

void ASektorCInformantNPC::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	VisualPulseTime += DeltaTime;
	if (ReportCooldown > 0.f)
	{
		ReportCooldown = FMath::Max(0.f, ReportCooldown - DeltaTime);
	}

	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	APlayerController* PC = World->GetFirstPlayerController();
	APawn* PlayerPawn = PC ? PC->GetPawn() : nullptr;

	// 1) Distracted by False Trail
	if (CurrentState == ESektorCInformantState::DistractedByTrail)
	{
		DistractionTimeRemaining -= DeltaTime;
		const float Dist2D = FVector::Dist2D(GetActorLocation(), DistractionTarget);
		if (Dist2D > 130.f)
		{
			MoveTowardsGroundPoint(DistractionTarget, PatrolSpeed * 1.15f, DeltaTime);
		}
		if (DistractionTimeRemaining <= 0.f)
		{
			CurrentState = ESektorCInformantState::IdleOrPatrol;
		}
	}
	else
	{
		// 2) Observation & Radio Reporting (hostile roles only)
		if (IsHostileRole())
		{
			TickObservation(DeltaTime, PlayerPawn);
		}

		// 3) Patrol movement if not currently reporting
		if (bPatrols && CurrentState == ESektorCInformantState::IdleOrPatrol)
		{
			if (PatrolPauseTimer > 0.f)
			{
				PatrolPauseTimer -= DeltaTime;
			}
			else
			{
				const FVector Goal = bHeadingToPatrolEnd ? PatrolEndLocation : HomeLocation;
				if (FVector::Dist2D(GetActorLocation(), Goal) < 50.f)
				{
					bHeadingToPatrolEnd = !bHeadingToPatrolEnd;
					PatrolPauseTimer = 2.0f;
				}
				else
				{
					MoveTowardsGroundPoint(Goal, PatrolSpeed, DeltaTime);
				}
			}
		}
	}

	UpdateStatusMarker(DeltaTime);
}

void ASektorCInformantNPC::TickObservation(float DeltaTime, APawn* PlayerPawn)
{
	UWorld* World = GetWorld();
	if (!World || !PlayerPawn)
	{
		return;
	}

	USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>();

	const FVector EyeLoc = GetActorLocation() + FVector(0.f, 0.f, 160.f);
	const FVector TargetLoc = PlayerPawn->GetActorLocation() + FVector(0.f, 0.f, 55.f);
	const FVector ToPlayer = TargetLoc - EyeLoc;
	const float Dist = ToPlayer.Size();

	bool bNoticed = false;
	if (Dist <= VisionRange && Dist > 25.f)
	{
		const float CosHalf = FMath::Cos(FMath::DegreesToRadians(VisionHalfAngleDeg));
		const float Dot = FVector::DotProduct(GetActorForwardVector(), ToPlayer / Dist);

		// Hearing check if player sprints or climbs nearby
		const float PlayerSpeed = PlayerPawn->GetVelocity().Size2D();
		const bool bHeard = (Dist <= HearingRange && PlayerSpeed > 520.f);

		if (Dot >= CosHalf || bHeard)
		{
			FHitResult Hit;
			FCollisionQueryParams Params(SCENE_QUERY_STAT(InformantLOS), false, this);
			const bool bHit = World->LineTraceSingleByChannel(Hit, EyeLoc, TargetLoc, ECC_Visibility, Params);
			if (!bHit || Hit.GetActor() == PlayerPawn || (Hit.GetActor() && Hit.GetActor()->IsOwnedBy(PlayerPawn)))
			{
				bNoticed = true;
			}
		}
	}

	if (CurrentState == ESektorCInformantState::ReportingToBoss)
	{
		// Face player while radioing Dr. Kaestner
		const FRotator LookRot = (PlayerPawn->GetActorLocation() - GetActorLocation()).Rotation();
		SetActorRotation(FMath::RInterpTo(GetActorRotation(), FRotator(0.f, LookRot.Yaw, 0.f), DeltaTime, 4.f));

		// Visible pulsing radio wave ring while calling Kaestner
		const float Radius = 45.f + FMath::Fmod(VisualPulseTime * 120.f, 90.f);
		DrawDebugCircle(World, GetActorLocation() + FVector(0.f, 0.f, 195.f), Radius, 16, FColor(255, 45, 35), false, -1.f, 0, 2.f, FVector(1,0,0), FVector(0,1,0), false);

		ReportCountdown -= DeltaTime;
		if (ReportCountdown <= 0.f)
		{
			if (Sub)
			{
				Sub->AddSuspicion(
					ReportSuspicionPenalty,
					FString::Printf(TEXT("Funkmeldung von %s (%s)"), *GetRoleDisplayName(), *Codename),
					GetActorLocation());
				Sub->ModifySocialScore(-6.f);
			}
			ReportCooldown = 14.0f;
			LocalSuspicion = 0.2f;
			CurrentState = ESektorCInformantState::IdleOrPatrol;
		}
		return;
	}

	if (bNoticed && ReportCooldown <= 0.f)
	{
		const float Mult = Sub ? Sub->GetPlayerSuspicionMultiplier(PlayerPawn) : 1.f;
		const float RoleMult = (InformantRole == ESektorCInformantRole::Blockwart) ? 1.15f : 0.90f;
		// Exposed informants are slightly easier to evade since Stephan knows who they are
		const float ExposedMult = bIsExposed ? 0.72f : 1.0f;

		LocalSuspicion = FMath::Clamp(LocalSuspicion + DeltaTime * 0.34f * Mult * RoleMult * ExposedMult, 0.f, 1.f);
		CurrentState = ESektorCInformantState::Suspicious;

		// Turn smoothly toward player when suspicious
		const FRotator LookRot = (PlayerPawn->GetActorLocation() - GetActorLocation()).Rotation();
		SetActorRotation(FMath::RInterpTo(GetActorRotation(), FRotator(0.f, LookRot.Yaw, 0.f), DeltaTime, 3.0f));

		if (LocalSuspicion >= 1.f)
		{
			CurrentState = ESektorCInformantState::ReportingToBoss;
			ReportCountdown = 3.0f;
			if (Sub)
			{
				Sub->NotifyCameraAlerting();
				Sub->PushHudAlert(
					FString::Printf(TEXT("WARNUNG: %s (%s) funkt an Dr. Kästner! [G] Falsche Fährte legen!"),
						*GetRoleDisplayName(), *Codename),
					FLinearColor(1.0f, 0.28f, 0.16f, 1.f),
					3.5f);
			}
		}
	}
	else
	{
		LocalSuspicion = FMath::Max(0.f, LocalSuspicion - DeltaTime * 0.25f);
		if (LocalSuspicion <= 0.05f)
		{
			CurrentState = ESektorCInformantState::IdleOrPatrol;
		}
	}
}

void ASektorCInformantNPC::MoveTowardsGroundPoint(const FVector& TargetXY, float Speed, float DeltaTime)
{
	const FVector CurLoc = GetActorLocation();
	FVector Dir = TargetXY - CurLoc;
	Dir.Z = 0.f;
	const float Dist = Dir.Size();
	if (Dist < 5.f)
	{
		return;
	}

	Dir /= Dist;
	const float Step = FMath::Min(Dist, Speed * DeltaTime);
	FVector NextLoc = CurLoc + Dir * Step;

	// Snap cleanly to sidewalk/ground height
	if (UWorld* World = GetWorld())
	{
		FHitResult Hit;
		FCollisionQueryParams Params(SCENE_QUERY_STAT(NpcGround), false, this);
		if (World->LineTraceSingleByChannel(Hit, NextLoc + FVector(0.f, 0.f, 140.f), NextLoc - FVector(0.f, 0.f, 260.f), ECC_Visibility, Params))
		{
			NextLoc.Z = Hit.ImpactPoint.Z;
		}
	}

	SetActorLocation(NextLoc);
	const FRotator DesiredRot(0.f, Dir.Rotation().Yaw, 0.f);
	SetActorRotation(FMath::RInterpTo(GetActorRotation(), DesiredRot, DeltaTime, 6.f));
}

void ASektorCInformantNPC::UpdateStatusMarker(float DeltaTime)
{
	if (!StatusMarkerMesh || !MarkerMatDyn)
	{
		return;
	}

	bool bOverlay = false;
	if (UWorld* World = GetWorld())
	{
		if (const USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
		{
			bOverlay = Sub->IsShadowProtocolOverlayActive();
		}
	}

	const bool bShow = bIsExposed
		|| bIsVerifiedCivilian
		|| bOverlay
		|| CurrentState == ESektorCInformantState::Suspicious
		|| CurrentState == ESektorCInformantState::ReportingToBoss
		|| CurrentState == ESektorCInformantState::DistractedByTrail;

	StatusMarkerMesh->SetVisibility(bShow);
	if (!bShow)
	{
		return;
	}

	StatusMarkerMesh->AddLocalRotation(FRotator(0.f, 90.f * DeltaTime, 0.f));
	const float BobZ = 212.f + FMath::Sin(VisualPulseTime * 3.5f) * 6.f;
	StatusMarkerMesh->SetRelativeLocation(FVector(0.f, 0.f, BobZ));

	FLinearColor Col(0.75f, 0.78f, 0.85f, 1.f);
	if (CurrentState == ESektorCInformantState::ReportingToBoss)
	{
		Col = FLinearColor(1.0f, 0.08f, 0.08f, 1.f);
	}
	else if (CurrentState == ESektorCInformantState::DistractedByTrail)
	{
		Col = FLinearColor(0.20f, 0.90f, 0.95f, 1.f);
	}
	else if (CurrentState == ESektorCInformantState::Suspicious)
	{
		Col = FLinearColor(0.98f, 0.75f, 0.12f, 1.f);
	}
	else if (bIsExposed)
	{
		Col = FLinearColor(0.96f, 0.22f, 0.18f, 1.f);
	}
	else if (bIsVerifiedCivilian)
	{
		Col = FLinearColor(0.24f, 0.88f, 0.42f, 1.f);
	}
	else if (bOverlay)
	{
		// In Shadow Protocol overlay, unexposed NPCs show neutral amber "?" until scanned with the directional mic
		Col = FLinearColor(0.92f, 0.78f, 0.30f, 1.f);
	}

	MarkerMatDyn->SetVectorParameterValue(TEXT("Color"), Col);
}
