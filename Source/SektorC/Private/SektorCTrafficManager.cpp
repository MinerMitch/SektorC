#include "SektorCTrafficManager.h"
#include "SektorCTrafficLane.h"
#include "SektorCTrafficVehicle.h"
#include "Components/SplineComponent.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/PlayerController.h"

ASektorCTrafficManager::ASektorCTrafficManager()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
}

void ASektorCTrafficManager::BeginPlay()
{
	Super::BeginPlay();

	if (!bEnableTraffic)
	{
		// GE142: NPC-Verkehr abgeschaltet - platzierte Verkehrsautos nur zur Laufzeit entfernen.
		ManagedLanes.Reset();
		ManagedVehicles.Reset();
		if (UWorld* TrafficWorld = GetWorld())
		{
			TArray<ASektorCTrafficVehicle*> ToRemove;
			for (TActorIterator<ASektorCTrafficVehicle> It(TrafficWorld); It; ++It)
			{
				if (*It) ToRemove.Add(*It);
			}
			for (ASektorCTrafficVehicle* Veh : ToRemove)
			{
				Veh->Destroy();
			}
		}
		SetActorTickEnabled(false);
		return;
	}

	ManagedLanes.Reset();
	ManagedVehicles.Reset();
	VehicleIgnoreList.Reset();

	UWorld* World = GetWorld();
	if (!World) return;

	for (TActorIterator<ASektorCTrafficLane> It(World); It; ++It)
	{
		if (*It) ManagedLanes.Add(*It);
	}
	for (TActorIterator<ASektorCTrafficVehicle> It(World); It; ++It)
	{
		if (*It)
		{
			ManagedVehicles.Add(*It);
			VehicleIgnoreList.Add(*It);
		}
	}

	if (ManagedLanes.Num() > 0)
	{
		for (int32 i = 0; i < ManagedVehicles.Num(); ++i)
		{
			ASektorCTrafficVehicle* Veh = ManagedVehicles[i];
			if (!Veh->AssignedLane)
			{
				Veh->AssignedLane = ManagedLanes[i % ManagedLanes.Num()];
			}
			Veh->CurrentSpeedCmS = Veh->CruiseSpeedCmS * 0.65f;
			Veh->SnapToLaneImmediate();
		}
	}
}

FVector ASektorCTrafficManager::GetViewerLocation() const
{
	UWorld* World = GetWorld();
	if (!World) return FVector::ZeroVector;

	if (APlayerController* PC = UGameplayStatics::GetPlayerController(World, 0))
	{
		if (APawn* Pawn = PC->GetPawn())
		{
			return Pawn->GetActorLocation();
		}
		if (PC->PlayerCameraManager)
		{
			return PC->PlayerCameraManager->GetCameraLocation();
		}
	}
	return GetActorLocation();
}

void ASektorCTrafficManager::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	if (!bEnableTraffic)
	{
		return;
	}

	if (ManagedVehicles.Num() == 0 || ManagedLanes.Num() == 0)
	{
		return;
	}

	const FVector ViewerLoc = GetViewerLocation();
	MidAccum += DeltaTime;
	FarAccum += DeltaTime;
	const bool bTickMid = (MidAccum >= 0.066f); // 15 Hz
	const bool bTickFar = (FarAccum >= 0.25f);  // 4 Hz
	const float MidDt = MidAccum;
	const float FarDt = FarAccum;
	if (bTickMid) MidAccum = 0.0f;
	if (bTickFar) FarAccum = 0.0f;

	// Group vehicles per lane and sort by DistanceAlongLane for exact O(N log N) headway calculation
	TMap<ASektorCTrafficLane*, TArray<ASektorCTrafficVehicle*>> LaneBuckets;
	for (ASektorCTrafficVehicle* Veh : ManagedVehicles)
	{
		if (IsValid(Veh) && IsValid(Veh->AssignedLane))
		{
			LaneBuckets.FindOrAdd(Veh->AssignedLane).Add(Veh);
		}
	}

	for (auto& Pair : LaneBuckets)
	{
		ASektorCTrafficLane* Lane = Pair.Key;
		TArray<ASektorCTrafficVehicle*>& List = Pair.Value;
		const float LaneLen = Lane->GetSplineLength();
		if (LaneLen < 100.0f) continue;

		List.Sort([](const ASektorCTrafficVehicle& A, const ASektorCTrafficVehicle& B)
		{
			return A.DistanceAlongLane < B.DistanceAlongLane;
		});

		const int32 N = List.Num();
		const bool bClosed = Lane->LaneSpline && Lane->LaneSpline->IsClosedLoop();

		for (int32 i = 0; i < N; ++i)
		{
			ASektorCTrafficVehicle* Veh = List[i];
			float AheadGap = 99999.0f;
			if (N > 1)
			{
				const int32 NextIdx = (i + 1) % N;
				ASektorCTrafficVehicle* Ahead = List[NextIdx];
				if (NextIdx > i)
				{
					AheadGap = (Ahead->DistanceAlongLane - Veh->DistanceAlongLane) - (Veh->VehicleHalfLengthCm + Ahead->VehicleHalfLengthCm);
				}
				else
				{
					// Open lanes wrap vehicles back to the start (see StepVehicle), so spacing is circular.
					// Without this, the last vehicle ignores traffic waiting at the lane start and piles into it.
					AheadGap = (LaneLen - Veh->DistanceAlongLane + Ahead->DistanceAlongLane) - (Veh->VehicleHalfLengthCm + Ahead->VehicleHalfLengthCm);
				}
			}

			const float DistToViewer = FVector::Dist(Veh->GetActorLocation(), ViewerLoc);
			if (DistToViewer <= NearLODDistanceCm)
			{
				Veh->StepVehicle(DeltaTime, AheadGap, true, VehicleIgnoreList);
			}
			else if (DistToViewer <= MidLODDistanceCm)
			{
				if (bTickMid)
				{
					Veh->StepVehicle(MidDt, AheadGap, false, VehicleIgnoreList);
				}
			}
			else
			{
				if (bTickFar)
				{
					Veh->StepVehicle(FarDt, AheadGap, false, VehicleIgnoreList);
				}
			}
		}
	}
}
