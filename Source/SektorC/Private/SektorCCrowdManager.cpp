#include "SektorCCrowdManager.h"
#include "SektorCSidewalkSpline.h"
#include "SektorCPedestrian.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/PlayerController.h"

ASektorCCrowdManager::ASektorCCrowdManager()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
}

void ASektorCCrowdManager::BeginPlay()
{
	Super::BeginPlay();

	ManagedSidewalks.Reset();
	ManagedPedestrians.Reset();

	UWorld* World = GetWorld();
	if (!World) return;

	for (TActorIterator<ASektorCSidewalkSpline> It(World); It; ++It)
	{
		if (*It) ManagedSidewalks.Add(*It);
	}
	for (TActorIterator<ASektorCPedestrian> It(World); It; ++It)
	{
		if (*It) ManagedPedestrians.Add(*It);
	}

	if (ManagedSidewalks.Num() > 0)
	{
		for (int32 i = 0; i < ManagedPedestrians.Num(); ++i)
		{
			ASektorCPedestrian* Ped = ManagedPedestrians[i];
			if (!Ped->AssignedSidewalk)
			{
				Ped->AssignedSidewalk = ManagedSidewalks[i % ManagedSidewalks.Num()];
			}
			Ped->ApplyModularSetup();
			Ped->SnapToSidewalkImmediate();
		}
	}
}

FVector ASektorCCrowdManager::GetViewerLocation(FVector& OutPlayerPawnLoc, bool& bOutHasPlayerPawn) const
{
	bOutHasPlayerPawn = false;
	OutPlayerPawnLoc = FVector::ZeroVector;
	UWorld* World = GetWorld();
	if (!World) return FVector::ZeroVector;

	if (APlayerController* PC = UGameplayStatics::GetPlayerController(World, 0))
	{
		if (APawn* Pawn = PC->GetPawn())
		{
			bOutHasPlayerPawn = true;
			OutPlayerPawnLoc = Pawn->GetActorLocation();
			return OutPlayerPawnLoc;
		}
		if (PC->PlayerCameraManager)
		{
			return PC->PlayerCameraManager->GetCameraLocation();
		}
	}
	return GetActorLocation();
}

void ASektorCCrowdManager::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	if (ManagedPedestrians.Num() == 0) return;

	FVector PlayerPawnLoc;
	bool bHasPlayerPawn = false;
	const FVector ViewerLoc = GetViewerLocation(PlayerPawnLoc, bHasPlayerPawn);

	MidAccum += DeltaTime;
	FarAccum += DeltaTime;
	const bool bTickMid = (MidAccum >= 0.066f); // 15 Hz
	const bool bTickFar = (FarAccum >= 0.25f);  // 4 Hz
	const float MidDt = MidAccum;
	const float FarDt = FarAccum;
	if (bTickMid) MidAccum = 0.0f;
	if (bTickFar) FarAccum = 0.0f;

	for (ASektorCPedestrian* Ped : ManagedPedestrians)
	{
		if (!IsValid(Ped) || !IsValid(Ped->AssignedSidewalk)) continue;

		const FVector PedLoc = Ped->GetActorLocation();
		const float DistToViewer = FVector::Dist(PedLoc, ViewerLoc);

		// Yield to player pawn if player is directly in front within PlayerYieldRadiusCm
		bool bShouldYield = false;
		if (bHasPlayerPawn && DistToViewer < PlayerYieldRadiusCm)
		{
			const FVector ToPlayer = (PlayerPawnLoc - PedLoc).GetSafeNormal2D();
			if (FVector::DotProduct(Ped->GetActorForwardVector().GetSafeNormal2D(), ToPlayer) > 0.25f)
			{
				bShouldYield = true;
			}
		}

		if (DistToViewer <= NearLODDistanceCm)
		{
			Ped->StepPedestrian(DeltaTime, DistToViewer, bShouldYield, true);
		}
		else if (DistToViewer <= MidLODDistanceCm)
		{
			if (bTickMid)
			{
				Ped->StepPedestrian(MidDt, DistToViewer, bShouldYield, false);
			}
		}
		else
		{
			if (bTickFar)
			{
				Ped->StepPedestrian(FarDt, DistToViewer, bShouldYield, false);
			}
		}
	}
}
