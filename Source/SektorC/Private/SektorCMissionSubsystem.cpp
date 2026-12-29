#include "SektorCMissionSubsystem.h"

#include "CollisionQueryParams.h"
#include "CollisionShape.h"
#include "Components/SplineComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "SektorCMissionObjectiveActor.h"
#include "SektorCSidewalkSpline.h"
#include "SektorCTrafficLane.h"
#include "WheeledVehiclePawn.h"

namespace
{
	const FName GSectorSchlossberg(TEXT("Schloßberg"));
	const FName GMissionAufklaerung(TEXT("Aufklaerung_Schlossberg"));
	const FName GObjVehicle(TEXT("Schlossberg_Fahrzeug"));
	const FName GObjRadio(TEXT("Schlossberg_Funkpunkt"));

	bool IsPlayerVehicleActor(const AWheeledVehiclePawn* Veh)
	{
		if (!IsValid(Veh))
		{
			return false;
		}
		const FString ClassName = Veh->GetClass()->GetName();
		const FString Label = Veh->GetActorNameOrLabel();
		auto Match = [&](const TCHAR* Key) { return ClassName.Contains(Key) || Label.Contains(Key); };
		return Match(TEXT("Offroad_Patrol")) || Match(TEXT("VehicleAdvSportsCar"))
			|| Match(TEXT("Offroad_Salzstrasse37")) || Match(TEXT("Auto_Salzstrasse37"));
	}
}

bool USektorCMissionSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	if (const UWorld* World = Cast<UWorld>(Outer))
	{
		return World->IsGameWorld();
	}
	return false;
}

void USektorCMissionSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	bDefaultMissionStarted = false;
	bRadioSpawnAttempted = false;
	HudToastRemaining = 0.f;
	HudToastMessage.Reset();
}

void USektorCMissionSubsystem::Deinitialize()
{
	ActiveObjectiveActor.Reset();
	CachedPlayerController.Reset();
	SectorProgress.Empty();
	Super::Deinitialize();
}

void USektorCMissionSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	TryStartDefaultMission();
}

TStatId USektorCMissionSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(USektorCMissionSubsystem, STATGROUP_Tickables);
}

void USektorCMissionSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	if (HudToastRemaining > 0.f)
	{
		HudToastRemaining = FMath::Max(0.f, HudToastRemaining - DeltaTime);
		if (HudToastRemaining <= 0.f)
		{
			HudToastMessage.Reset();
		}
	}

	if (!bDefaultMissionStarted)
	{
		TryStartDefaultMission();
	}

	if (!HasActiveMission())
	{
		return;
	}

	RefreshObjectiveRuntime();
	TryCompleteApproachObjectives();
}

void USektorCMissionSubsystem::EnsureStartMissionForPlayer(APlayerController* PC)
{
	if (PC)
	{
		CachedPlayerController = PC;
	}
	TryStartDefaultMission();
}

void USektorCMissionSubsystem::TryStartDefaultMission()
{
	UWorld* World = GetWorld();
	if (!World || !World->IsGameWorld() || bDefaultMissionStarted)
	{
		return;
	}

	if (!GetPlayerPawn())
	{
		return;
	}

	StartMission();
}

void USektorCMissionSubsystem::StartMission()
{
	UWorld* World = GetWorld();
	if (!World || !World->IsGameWorld())
	{
		return;
	}

	if (bDefaultMissionStarted && ActiveMission.bActive)
	{
		return;
	}

	if (APawn* Pawn = GetPlayerPawn())
	{
		CachedSpawnOrigin = Pawn->GetActorLocation();
		bHasCachedSpawnOrigin = true;
	}

	BuildSchlossbergStartMission();
	bDefaultMissionStarted = true;
	SpawnRadioObjectiveIfNeeded();
	RefreshObjectiveRuntime();
	PushHudToast(TEXT("Neue Mission: Aufklärung am Schloßberg"), 4.0f);
}

void USektorCMissionSubsystem::BuildSchlossbergStartMission()
{
	FSektorCSectorProgress& Sector = SectorProgress.FindOrAdd(GSectorSchlossberg);
	Sector.SectorName = GSectorSchlossberg;
	Sector.ControlPercent = 0.f;
	Sector.CompletedMissions = 0;
	Sector.TotalMissions = 1;

	ActiveMission = FSektorCMission();
	ActiveMission.Id = GMissionAufklaerung;
	ActiveMission.Title = NSLOCTEXT("SektorC", "MissionAufklaerungTitle", "Aufklärung am Schloßberg");
	ActiveMission.SectorName = GSectorSchlossberg;
	ActiveMission.bActive = true;
	ActiveMission.bCompleted = false;

	FSektorCMissionObjective VehicleObj;
	VehicleObj.Id = GObjVehicle;
	VehicleObj.Title = NSLOCTEXT("SektorC", "ObjVehicleTitle", "Einsatzfahrzeug übernehmen");
	VehicleObj.Description = NSLOCTEXT("SektorC", "ObjVehicleDesc", "Nähere dich dem Einsatzfahrzeug oder steige ein.");
	VehicleObj.TriggerRadius = 520.f;
	VehicleObj.bRequireInteract = false;
	VehicleObj.bCompleted = false;
	if (APawn* Pawn = GetPlayerPawn())
	{
		if (AWheeledVehiclePawn* Veh = FindNearestPlayerVehicle(Pawn->GetActorLocation()))
		{
			VehicleObj.TargetLocation = Veh->GetActorLocation();
		}
		else
		{
			VehicleObj.TargetLocation = Pawn->GetActorLocation();
		}
	}

	FSektorCMissionObjective RadioObj;
	RadioObj.Id = GObjRadio;
	RadioObj.Title = NSLOCTEXT("SektorC", "ObjRadioTitle", "Funkpunkt Schloßberg sichern");
	RadioObj.Description = NSLOCTEXT("SektorC", "ObjRadioDesc", "Sichere den Funkpunkt abseits der Fahrbahn mit [E].");
	RadioObj.TriggerRadius = 280.f;
	RadioObj.bRequireInteract = true;
	RadioObj.bCompleted = false;

	ActiveMission.Objectives.Add(VehicleObj);
	ActiveMission.Objectives.Add(RadioObj);
}

FSektorCMissionObjective USektorCMissionSubsystem::GetCurrentObjective() const
{
	const int32 Index = FindCurrentObjectiveIndex();
	if (ActiveMission.Objectives.IsValidIndex(Index))
	{
		return ActiveMission.Objectives[Index];
	}
	return FSektorCMissionObjective();
}

FSektorCSectorProgress USektorCMissionSubsystem::GetSectorProgress(FName SectorName) const
{
	if (const FSektorCSectorProgress* Found = SectorProgress.Find(SectorName))
	{
		return *Found;
	}
	FSektorCSectorProgress Empty;
	Empty.SectorName = SectorName;
	return Empty;
}

bool USektorCMissionSubsystem::HasCurrentObjective() const
{
	return HasActiveMission() && ActiveMission.Objectives.IsValidIndex(FindCurrentObjectiveIndex());
}

FVector USektorCMissionSubsystem::GetCurrentObjectiveWorldLocation() const
{
	if (ASektorCMissionObjectiveActor* Actor = ActiveObjectiveActor.Get())
	{
		const FSektorCMissionObjective Obj = GetCurrentObjective();
		if (Obj.Id == GObjRadio)
		{
			return Actor->GetActorLocation();
		}
	}
	return GetCurrentObjective().TargetLocation;
}

int32 USektorCMissionSubsystem::FindCurrentObjectiveIndex() const
{
	for (int32 i = 0; i < ActiveMission.Objectives.Num(); ++i)
	{
		if (!ActiveMission.Objectives[i].bCompleted)
		{
			return i;
		}
	}
	return INDEX_NONE;
}

void USektorCMissionSubsystem::CompleteCurrentObjective()
{
	const int32 Index = FindCurrentObjectiveIndex();
	if (!ActiveMission.Objectives.IsValidIndex(Index))
	{
		return;
	}

	ActiveMission.Objectives[Index].bCompleted = true;
	AdvanceObjective();
}

void USektorCMissionSubsystem::AdvanceObjective()
{
	const int32 NextIndex = FindCurrentObjectiveIndex();
	if (NextIndex == INDEX_NONE)
	{
		ActiveMission.bActive = false;
		ActiveMission.bCompleted = true;
		if (ASektorCMissionObjectiveActor* Actor = ActiveObjectiveActor.Get())
		{
			Actor->SetObjectiveCompletedVisuals();
		}
		ApplySectorProgressAfterMission();
		PushHudToast(TEXT("Mission abgeschlossen · Schloßberg 25%"), 4.5f);
		return;
	}

	RefreshObjectiveRuntime();
	const FSektorCMissionObjective Current = ActiveMission.Objectives[NextIndex];
	PushHudToast(FString::Printf(TEXT("Neues Ziel: %s"), *Current.Title.ToString()), 3.2f);
}

void USektorCMissionSubsystem::NotifyPlayerEnteredVehicle()
{
	if (!HasActiveMission())
	{
		return;
	}
	const FSektorCMissionObjective Current = GetCurrentObjective();
	if (Current.Id == GObjVehicle && !Current.bCompleted)
	{
		CompleteCurrentObjective();
	}
}

void USektorCMissionSubsystem::NotifyObjectiveInteracted(FName ObjectiveId)
{
	if (!HasActiveMission() || ObjectiveId.IsNone())
	{
		return;
	}

	const FSektorCMissionObjective Current = GetCurrentObjective();
	if (Current.Id == ObjectiveId && !Current.bCompleted)
	{
		CompleteCurrentObjective();
	}
}

void USektorCMissionSubsystem::RefreshObjectiveRuntime()
{
	UpdateVehicleObjectiveTarget();
	SpawnRadioObjectiveIfNeeded();

	if (ASektorCMissionObjectiveActor* Actor = ActiveObjectiveActor.Get())
	{
		for (FSektorCMissionObjective& Obj : ActiveMission.Objectives)
		{
			if (Obj.Id == GObjRadio)
			{
				Obj.TargetLocation = Actor->GetActorLocation();
				break;
			}
		}
	}
}

void USektorCMissionSubsystem::UpdateVehicleObjectiveTarget()
{
	const int32 Index = FindCurrentObjectiveIndex();
	if (!ActiveMission.Objectives.IsValidIndex(Index))
	{
		return;
	}
	if (ActiveMission.Objectives[Index].Id != GObjVehicle)
	{
		return;
	}

	APawn* Pawn = GetPlayerPawn();
	if (!Pawn)
	{
		return;
	}

	if (AWheeledVehiclePawn* Veh = FindNearestPlayerVehicle(Pawn->GetActorLocation()))
	{
		ActiveMission.Objectives[Index].TargetLocation = Veh->GetActorLocation();
	}
}

void USektorCMissionSubsystem::TryCompleteApproachObjectives()
{
	const int32 Index = FindCurrentObjectiveIndex();
	if (!ActiveMission.Objectives.IsValidIndex(Index))
	{
		return;
	}

	FSektorCMissionObjective& Obj = ActiveMission.Objectives[Index];
	APawn* Pawn = GetPlayerPawn();
	if (!Pawn)
	{
		return;
	}

	if (Obj.Id == GObjVehicle && !Obj.bCompleted)
	{
		if (Cast<AWheeledVehiclePawn>(Pawn))
		{
			CompleteCurrentObjective();
			return;
		}

		if (AWheeledVehiclePawn* Veh = FindNearestPlayerVehicle(Pawn->GetActorLocation()))
		{
			const float DistSq = FVector::DistSquared(Pawn->GetActorLocation(), Veh->GetActorLocation());
			if (DistSq <= FMath::Square(Obj.TriggerRadius))
			{
				CompleteCurrentObjective();
			}
		}
		return;
	}

	if (!Obj.bRequireInteract && !Obj.bCompleted)
	{
		const float DistSq = FVector::DistSquared(Pawn->GetActorLocation(), Obj.TargetLocation);
		if (DistSq <= FMath::Square(Obj.TriggerRadius))
		{
			CompleteCurrentObjective();
		}
	}
}

void USektorCMissionSubsystem::SpawnRadioObjectiveIfNeeded()
{
	if (ActiveObjectiveActor.IsValid())
	{
		return;
	}

	UWorld* World = GetWorld();
	APawn* Pawn = GetPlayerPawn();
	if (!World || !Pawn)
	{
		return;
	}

	const FVector SpawnOrigin = bHasCachedSpawnOrigin ? CachedSpawnOrigin : Pawn->GetActorLocation();
	FVector SpawnLoc = FVector::ZeroVector;
	if (!FindSafeRadioSpawnLocation(SpawnOrigin, SpawnLoc))
	{
		if (!bRadioSpawnAttempted)
		{
			bRadioSpawnAttempted = true;
			UE_LOG(LogTemp, Warning, TEXT("SektorC Mission: kein sicherer Gehweg-Platz fuer den Funkpunkt gefunden, erneuter Versuch folgt."));
		}
		return;
	}

	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	Params.Name = TEXT("SektorC_Funkpunkt_Schlossberg");
	ASektorCMissionObjectiveActor* Actor = World->SpawnActor<ASektorCMissionObjectiveActor>(
		ASektorCMissionObjectiveActor::StaticClass(),
		SpawnLoc,
		FRotator::ZeroRotator,
		Params);
	if (!Actor)
	{
		return;
	}

	Actor->ConfigureForObjective(
		GObjRadio,
		NSLOCTEXT("SektorC", "RadioInteractPrompt", "Funkpunkt sichern"),
		true,
		280.f);
	ActiveObjectiveActor = Actor;
	bRadioSpawnAttempted = true;

	const int32 Index = FindCurrentObjectiveIndex();
	if (ActiveMission.Objectives.IsValidIndex(Index) && ActiveMission.Objectives[Index].Id == GObjRadio)
	{
		ActiveMission.Objectives[Index].TargetLocation = Actor->GetActorLocation();
	}
}

bool USektorCMissionSubsystem::FindSafeRadioSpawnLocation(const FVector& SpawnOrigin, FVector& OutLocation) const
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return false;
	}

	struct FCandidate
	{
		FVector Location = FVector::ZeroVector;
		float Score = TNumericLimits<float>::Max();
	};
	FCandidate Best;

	auto Consider = [&](const FVector& XY, float PreferredDist)
	{
		FVector Ground;
		if (!TraceGround(XY, SpawnOrigin.Z, Ground))
		{
			return;
		}
		if (IsOnRoadway(Ground))
		{
			return;
		}

		const float Dist = FVector::Dist2D(SpawnOrigin, Ground);
		if (Dist < 2000.f || Dist > 3500.f)
		{
			return;
		}

		FCollisionQueryParams Params(SCENE_QUERY_STAT(SektorCRadioSpawn), false);
		if (World->OverlapBlockingTestByChannel(
			Ground + FVector(0.f, 0.f, 90.f),
			FQuat::Identity,
			ECC_Pawn,
			FCollisionShape::MakeCapsule(34.f, 88.f),
			Params))
		{
			return;
		}

		const float DistScore = FMath::Abs(Dist - PreferredDist);
		const float HeightScore = FMath::Abs(Ground.Z - SpawnOrigin.Z) * 0.35f;
		const float Score = DistScore + HeightScore;
		if (Score < Best.Score)
		{
			Best.Score = Score;
			Best.Location = Ground;
		}
	};

	// 1) Prefer actual sidewalk splines 20-35 m from spawn.
	for (TActorIterator<ASektorCSidewalkSpline> It(World); It; ++It)
	{
		ASektorCSidewalkSpline* Walk = *It;
		if (!IsValid(Walk) || !Walk->SidewalkSpline)
		{
			continue;
		}
		const float Length = Walk->SidewalkSpline->GetSplineLength();
		const int32 Samples = FMath::Clamp(FMath::RoundToInt(Length / 180.f), 4, 48);
		for (int32 i = 0; i <= Samples; ++i)
		{
			const float DistAlong = (Samples > 0) ? (Length * static_cast<float>(i) / static_cast<float>(Samples)) : 0.f;
			const FVector Point = Walk->SidewalkSpline->GetLocationAtDistanceAlongSpline(DistAlong, ESplineCoordinateSpace::World);
			Consider(Point, 2800.f);
		}
	}

	if (Best.Score < TNumericLimits<float>::Max())
	{
		OutLocation = Best.Location;
		return true;
	}

	// 2) Lateral sidewalk probes around spawn: never straight down the carriageway.
	FVector Forward = FVector::ForwardVector;
	FVector Right = FVector::RightVector;
	if (APawn* Pawn = GetPlayerPawn())
	{
		Forward = Pawn->GetActorForwardVector();
		Right = Pawn->GetActorRightVector();
		Forward.Z = 0.f;
		Right.Z = 0.f;
		Forward.Normalize();
		Right.Normalize();
	}

	const float Distances[] = { 2200.f, 2600.f, 3000.f, 3400.f };
	const float Lateral[] = { 420.f, 620.f, 860.f, -420.f, -620.f, -860.f };
	for (float Dist : Distances)
	{
		for (float Side : Lateral)
		{
			Consider(SpawnOrigin + Forward * Dist + Right * Side, Dist);
			Consider(SpawnOrigin + Right * Dist + Forward * (Side * 0.25f), Dist);
			Consider(SpawnOrigin - Right * Dist + Forward * (Side * 0.25f), Dist);
		}
	}

	if (Best.Score < TNumericLimits<float>::Max())
	{
		OutLocation = Best.Location;
		return true;
	}

	// 3) Last resort: grounded lateral offset beside spawn, still rejected if clearly on a lane.
	const FVector FallbackXY = SpawnOrigin + Right * 2400.f + Forward * 400.f;
	FVector Ground;
	if (TraceGround(FallbackXY, SpawnOrigin.Z, Ground) && !IsOnRoadway(Ground))
	{
		OutLocation = Ground;
		return true;
	}

	return false;
}

bool USektorCMissionSubsystem::IsOnRoadway(const FVector& Location) const
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return false;
	}

	for (TActorIterator<ASektorCTrafficLane> It(World); It; ++It)
	{
		ASektorCTrafficLane* Lane = *It;
		if (!IsValid(Lane) || !Lane->LaneSpline)
		{
			continue;
		}
		const float Key = Lane->LaneSpline->FindInputKeyClosestToWorldLocation(Location);
		const FVector Closest = Lane->LaneSpline->GetLocationAtSplineInputKey(Key, ESplineCoordinateSpace::World);
		const float HalfWidth = FMath::Max(180.f, Lane->LaneWidthCm * 0.55f);
		if (FVector::Dist2D(Location, Closest) < HalfWidth)
		{
			return true;
		}
	}
	return false;
}

bool USektorCMissionSubsystem::TraceGround(const FVector& XYOrigin, float ProbeZ, FVector& OutGround) const
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return false;
	}

	FCollisionQueryParams Params(SCENE_QUERY_STAT(SektorCMissionGround), false);
	const FVector Start(XYOrigin.X, XYOrigin.Y, ProbeZ + 450.f);
	const FVector End(XYOrigin.X, XYOrigin.Y, ProbeZ - 1400.f);

	FHitResult Hit;
	const bool bHit = World->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Params)
		|| World->LineTraceSingleByChannel(Hit, Start, End, ECC_WorldStatic, Params);
	if (!bHit)
	{
		return false;
	}
	if (Hit.ImpactNormal.Z < 0.65f)
	{
		return false;
	}

	OutGround = Hit.ImpactPoint;
	return true;
}

AWheeledVehiclePawn* USektorCMissionSubsystem::FindNearestPlayerVehicle(const FVector& FromLocation) const
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return nullptr;
	}

	AWheeledVehiclePawn* BestPlayer = nullptr;
	AWheeledVehiclePawn* BestAny = nullptr;
	float BestPlayerDistSq = TNumericLimits<float>::Max();
	float BestAnyDistSq = TNumericLimits<float>::Max();

	for (TActorIterator<AWheeledVehiclePawn> It(World); It; ++It)
	{
		AWheeledVehiclePawn* Veh = *It;
		if (!IsValid(Veh))
		{
			continue;
		}
		const float DistSq = FVector::DistSquared(FromLocation, Veh->GetActorLocation());
		if (DistSq < BestAnyDistSq)
		{
			BestAnyDistSq = DistSq;
			BestAny = Veh;
		}
		if (IsPlayerVehicleActor(Veh) && DistSq < BestPlayerDistSq)
		{
			BestPlayerDistSq = DistSq;
			BestPlayer = Veh;
		}
	}

	return BestPlayer ? BestPlayer : BestAny;
}

APawn* USektorCMissionSubsystem::GetPlayerPawn() const
{
	if (APlayerController* PC = CachedPlayerController.Get())
	{
		if (APawn* Pawn = PC->GetPawn())
		{
			return Pawn;
		}
	}

	if (UWorld* World = GetWorld())
	{
		if (APlayerController* PC = World->GetFirstPlayerController())
		{
			return PC->GetPawn();
		}
	}
	return nullptr;
}

void USektorCMissionSubsystem::PushHudToast(const FString& Message, float Duration)
{
	HudToastMessage = Message;
	HudToastRemaining = Duration;
}

void USektorCMissionSubsystem::ApplySectorProgressAfterMission()
{
	FSektorCSectorProgress& Sector = SectorProgress.FindOrAdd(GSectorSchlossberg);
	Sector.SectorName = GSectorSchlossberg;
	Sector.CompletedMissions = FMath::Max(Sector.CompletedMissions, 1);
	Sector.TotalMissions = FMath::Max(Sector.TotalMissions, 1);
	Sector.ControlPercent = 25.f;
}
