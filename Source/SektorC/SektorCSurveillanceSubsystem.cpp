#include "SektorCSurveillanceSubsystem.h"

#include "DrawDebugHelpers.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "SektorCFalseTrail.h"
#include "SektorCInformantNPC.h"
#include "SektorCSurveillanceCamera.h"
#include "SektorCTraversalComponent.h"
#include "WheeledVehiclePawn.h"

#include "HAL/IConsoleManager.h"
// GE65: Schalter fuer die Story-Missionen von Camila & Dr. Kaestner (0 = Standby, 1 = aktiv). Dauerhaft: DefaultEngine.ini [ConsoleVariables] sc.StoryMissions=1
static TAutoConsoleVariable<int32> CVarSektorCStoryMissions(TEXT("sc.StoryMissions"), 0, TEXT("SektorC: Story-Missionen Camila/Kaestner (0=aus/Standby, 1=an)"), ECVF_Default);
static bool SC_StoryOn_Sub() { return CVarSektorCStoryMissions.GetValueOnGameThread() != 0; }


bool USektorCSurveillanceSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	if (const UWorld* World = Cast<UWorld>(Outer))
	{
		return World->IsGameWorld();
	}
	return false;
}

void USektorCSurveillanceSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	KaestnerSuspicion = 0.f;
	SocialScore = 78.f;
	CamilaCameraScore = 0;
	ExposedInformantCount = 0;
}

void USektorCSurveillanceSubsystem::Deinitialize()
{
	RegisteredCameras.Empty();
	RegisteredInformants.Empty();
	Super::Deinitialize();
}

TStatId USektorCSurveillanceSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(USektorCSurveillanceSubsystem, STATGROUP_Tickables);
}

void USektorCSurveillanceSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	if (!SC_StoryOn_Sub()) // GE65 Standby
	{
		LatestAlertMessage.Reset();
		bShadowProtocolOverlayActive = false;
		return;
	}

	if (ShadowProtocolCooldown > 0.f)
	{
		ShadowProtocolCooldown = FMath::Max(0.f, ShadowProtocolCooldown - DeltaTime);
	}
	if (FalseTrailCooldown > 0.f)
	{
		FalseTrailCooldown = FMath::Max(0.f, FalseTrailCooldown - DeltaTime);
	}
	if (SocialScoreWashTimeRemaining > 0.f)
	{
		SocialScoreWashTimeRemaining = FMath::Max(0.f, SocialScoreWashTimeRemaining - DeltaTime);
		if (SocialScoreWashTimeRemaining <= 0.f)
		{
			PushHudAlert(TEXT("CAMILA: Social-Score-Wäsche abgelaufen."), FLinearColor(0.92f, 0.68f, 0.18f, 1.f), 4.0f);
		}
	}
	if (ShadowProtocolUsageHeat > 0.f)
	{
		ShadowProtocolUsageHeat = FMath::Max(0.f, ShadowProtocolUsageHeat - DeltaTime * 0.015f);
	}
	if (LatestAlertTimeRemaining > 0.f)
	{
		LatestAlertTimeRemaining = FMath::Max(0.f, LatestAlertTimeRemaining - DeltaTime);
	}

	// Natural suspicion decay if no recent detection for 3.5 seconds
	const UWorld* World = GetWorld();
	if (World && KaestnerSuspicion > 0.f && (World->GetTimeSeconds() - LastAlertInputTime) > 3.5)
	{
		KaestnerSuspicion = FMath::Max(0.f, KaestnerSuspicion - SuspicionDecayPerSecond * DeltaTime);
	}

	// Cleanup stale weak pointers periodically
	RegisteredCameras.RemoveAll([](const TWeakObjectPtr<ASektorCSurveillanceCamera>& Ptr) { return !Ptr.IsValid(); });
	RegisteredInformants.RemoveAll([](const TWeakObjectPtr<ASektorCInformantNPC>& Ptr) { return !Ptr.IsValid(); });
}

void USektorCSurveillanceSubsystem::AddSuspicion(float Delta, const FString& SourceReason, FVector AlertLocation)
{
	if (Delta <= 0.f)
	{
		return;
	}

	const ESektorCSuspicionLevel PrevLevel = GetSuspicionLevel();
	KaestnerSuspicion = FMath::Clamp(KaestnerSuspicion + Delta, 0.f, 100.f);

	if (const UWorld* World = GetWorld())
	{
		LastAlertInputTime = World->GetTimeSeconds();
	}

	const ESektorCSuspicionLevel NewLevel = GetSuspicionLevel();
	if (NewLevel > PrevLevel)
	{
		PushHudAlert(
			FString::Printf(TEXT("DR. KÄSTNER ESKALATION: %s (%s)"), *GetSuspicionLevelLabel(), *SourceReason),
			FLinearColor(0.95f, 0.22f, 0.18f, 1.f),
			5.5f);
	}
	else if (!SourceReason.IsEmpty() && Delta >= 5.f)
	{
		PushHudAlert(
			FString::Printf(TEXT("VERDACHT +%.0f%%: %s"), Delta, *SourceReason),
			FLinearColor(0.95f, 0.58f, 0.16f, 1.f),
			3.8f);
	}
}

void USektorCSurveillanceSubsystem::ReduceSuspicion(float Amount, const FString& Reason)
{
	if (Amount <= 0.f)
	{
		return;
	}

	KaestnerSuspicion = FMath::Clamp(KaestnerSuspicion - Amount, 0.f, 100.f);
	if (!Reason.IsEmpty())
	{
		PushHudAlert(
			FString::Printf(TEXT("VERDACHT -%.0f%%: %s"), Amount, *Reason),
			FLinearColor(0.24f, 0.85f, 0.62f, 1.f),
			3.8f);
	}
}

ESektorCSuspicionLevel USektorCSurveillanceSubsystem::GetSuspicionLevel() const
{
	if (KaestnerSuspicion >= 90.f) return ESektorCSuspicionLevel::Abriegelung;
	if (KaestnerSuspicion >= 70.f) return ESektorCSuspicionLevel::Geheimdienst;
	if (KaestnerSuspicion >= 45.f) return ESektorCSuspicionLevel::Bezirk;
	if (KaestnerSuspicion >= 20.f) return ESektorCSuspicionLevel::Verdacht;
	return ESektorCSuspicionLevel::Unauffaellig;
}

FString USektorCSurveillanceSubsystem::GetSuspicionLevelLabel() const
{
	switch (GetSuspicionLevel())
	{
	case ESektorCSuspicionLevel::Unauffaellig: return TEXT("Unauffällig");
	case ESektorCSuspicionLevel::Verdacht:     return TEXT("Stufe 1 · Verdacht");
	case ESektorCSuspicionLevel::Bezirk:       return TEXT("Stufe 2 · Bezirksfahndung");
	case ESektorCSuspicionLevel::Geheimdienst: return TEXT("Stufe 3 · Geheimdienst");
	case ESektorCSuspicionLevel::Abriegelung:  return TEXT("Stufe 4 · Abriegelung");
	default:                                   return TEXT("Unauffällig");
	}
}

void USektorCSurveillanceSubsystem::ToggleShadowProtocolOverlay()
{
	if (!SC_StoryOn_Sub()) { return; } // GE65
	bShadowProtocolOverlayActive = !bShadowProtocolOverlayActive;
	PushHudAlert(
		bShadowProtocolOverlayActive
			? TEXT("SCHATTENPROTOKOLL-SCAN AKTIV — Kamerakegel & Spitzel-Marker sichtbar")
			: TEXT("SCHATTENPROTOKOLL-SCAN DEAKTIVIERT"),
		FLinearColor(0.18f, 0.86f, 0.96f, 1.f),
		3.0f);
}

bool USektorCSurveillanceSubsystem::TriggerShadowProtocolHack(APlayerController* PC)
{
	if (!SC_StoryOn_Sub()) { return false; } // GE65
	if (!PC)
	{
		return false;
	}

	if (ShadowProtocolCooldown > 0.f)
	{
		PushHudAlert(
			FString::Printf(TEXT("CAMILA: Verbindung lädt nach (%.1fs)..."), ShadowProtocolCooldown),
			FLinearColor(0.92f, 0.68f, 0.18f, 1.f),
			2.5f);
		return false;
	}

	FVector CamLoc;
	FRotator CamRot;
	PC->GetPlayerViewPoint(CamLoc, CamRot);
	const FVector CamDir = CamRot.Vector();

	// 1) Find best camera in crosshair focus or within 32 m
	ASektorCSurveillanceCamera* BestCam = nullptr;
	float BestScore = -1.f;

	for (const TWeakObjectPtr<ASektorCSurveillanceCamera>& CamPtr : RegisteredCameras)
	{
		ASektorCSurveillanceCamera* Cam = CamPtr.Get();
		if (!Cam || Cam->IsHacked())
		{
			continue;
		}

		const FVector ToCam = Cam->GetActorLocation() - CamLoc;
		const float Dist = ToCam.Size();
		if (Dist > 3400.f)
		{
			continue;
		}

		const float Dot = FVector::DotProduct(CamDir, ToCam.GetSafeNormal());
		if (Dot > 0.72f)
		{
			const float CandidateScore = Dot * 2.0f - (Dist / 3400.f);
			if (CandidateScore > BestScore)
			{
				BestScore = CandidateScore;
				BestCam = Cam;
			}
		}
	}

	// Calculate Kaestner risk feedback (repeated Shadow Protocol use raises suspicion against Camila!)
	const float KaestnerRiskPenalty = 7.0f + FMath::Clamp(ShadowProtocolUsageHeat * 14.0f, 0.f, 16.0f);
	ShadowProtocolUsageHeat = FMath::Clamp(ShadowProtocolUsageHeat + 0.45f, 0.f, 1.5f);
	ShadowProtocolCooldown = ShadowProtocolHackCooldownSec;

	if (BestCam)
	{
		BestCam->HackCamera(CameraHackDurationSec);
		AddCameraScore(150, TEXT("Kamera per Schattenprotokoll umgelenkt"));
		AddSuspicion(KaestnerRiskPenalty, TEXT("Schattenprotokoll-Spur (Kästners Verdacht gegen Camila)"));
		PushHudAlert(
			FString::Printf(TEXT("CAMILA: Kamera blindgeschaltet (%.0fs) · +150 Score · Kästner +%.0f%%"),
				CameraHackDurationSec, KaestnerRiskPenalty),
			FLinearColor(0.18f, 0.88f, 0.96f, 1.f),
			4.8f);
		return true;
	}

	// 2) No camera in crosshair -> Camila washes Stephan's Social Score for 10 min (GDD)
	SocialScore = FMath::Clamp(FMath::Max(SocialScore, 92.f), 0.f, 100.f);
	SocialScoreWashTimeRemaining = SocialScoreWashDurationSec;
	AddCameraScore(90, TEXT("Social-Score-Wäsche aus der Parteifalte"));
	AddSuspicion(KaestnerRiskPenalty + 4.0f, TEXT("Social-Score-Manipulation (Kästners Prüfalarm)"));
	PushHudAlert(
		FString::Printf(TEXT("CAMILA: Social Score für 10 Min. weißgewaschen! · Kästner +%.0f%%"),
			KaestnerRiskPenalty + 4.0f),
		FLinearColor(0.22f, 0.92f, 0.78f, 1.f),
		5.0f);
	return true;
}

void USektorCSurveillanceSubsystem::AddCameraScore(int32 Points, const FString& Reason)
{
	CamilaCameraScore = FMath::Max(0, CamilaCameraScore + Points);
}

void USektorCSurveillanceSubsystem::ModifySocialScore(float Delta)
{
	if (Delta < 0.f && IsSocialScoreWashed())
	{
		Delta *= 0.35f;
	}
	SocialScore = FMath::Clamp(SocialScore + Delta, 0.f, 100.f);
}

float USektorCSurveillanceSubsystem::GetPlayerSuspicionMultiplier(APawn* PlayerPawn) const
{
	if (!PlayerPawn)
	{
		return 1.f;
	}

	float Mult = 1.f;

	if (const USektorCTraversalComponent* Traversal = PlayerPawn->FindComponentByClass<USektorCTraversalComponent>())
	{
		if (Traversal->GetClimbMode() != ESektorCClimbMode::None)
		{
			Mult *= 1.65f; // Climbing downspouts/facades is highly suspicious!
		}
	}

	const float Speed = PlayerPawn->GetVelocity().Size2D();
	if (Cast<AWheeledVehiclePawn>(PlayerPawn))
	{
		if (Speed > 1400.f)
		{
			Mult *= 1.45f; // Speeding past Apparat cameras
		}
	}
	else if (Speed > 620.f)
	{
		Mult *= 1.30f; // Sprinting on foot
	}

	if (IsSocialScoreWashed())
	{
		Mult *= 0.48f; // Camila's Social Score wash reduces suspicion build-up
	}

	return Mult;
}

ASektorCFalseTrail* USektorCSurveillanceSubsystem::DeployFalseTrail(APlayerController* PC)
{
	if (!PC || !GetWorld())
	{
		return nullptr;
	}

	if (FalseTrailCooldown > 0.f)
	{
		PushHudAlert(
			FString::Printf(TEXT("FALSCHE FÄHRTE: Bereit in %.1fs..."), FalseTrailCooldown),
			FLinearColor(0.92f, 0.68f, 0.18f, 1.f),
			2.5f);
		return nullptr;
	}

	APawn* Pawn = PC->GetPawn();
	if (!Pawn)
	{
		return nullptr;
	}

	const FVector Forward = Pawn->GetActorForwardVector();
	FVector SpawnLoc = Pawn->GetActorLocation() + Forward * 120.f;

	// Snap to ground via LineTrace
	FHitResult Hit;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(FalseTrailGround), false, Pawn);
	const FVector TraceStart = SpawnLoc + FVector(0.f, 0.f, 120.f);
	const FVector TraceEnd = SpawnLoc - FVector(0.f, 0.f, 400.f);
	if (GetWorld()->LineTraceSingleByChannel(Hit, TraceStart, TraceEnd, ECC_Visibility, Params))
	{
		SpawnLoc = Hit.ImpactPoint + FVector(0.f, 0.f, 4.f);
	}

	FActorSpawnParameters SpawnParams;
	SpawnParams.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	ASektorCFalseTrail* Trail = GetWorld()->SpawnActor<ASektorCFalseTrail>(
		ASektorCFalseTrail::StaticClass(),
		SpawnLoc,
		Pawn->GetActorRotation(),
		SpawnParams);

	if (Trail)
	{
		FalseTrailCooldown = FalseTrailCooldownSec;
		const int32 LuredCount = Trail->TriggerLurePulse();
		if (LuredCount > 0)
		{
			AddCameraScore(120, TEXT("Spitzel auf falsche Fährte gelockt"));
			ReduceSuspicion(10.f, FString::Printf(TEXT("Falsche Fährte lenkt %d Spitzel/Blockwarte ab"), LuredCount));
		}
		else
		{
			PushHudAlert(TEXT("FALSCHE FÄHRTE GELEGT — Seebenisch-Transponder sendet Ködersignal (35 m)"),
				FLinearColor(0.95f, 0.78f, 0.22f, 1.f), 4.0f);
		}
	}

	return Trail;
}

void USektorCSurveillanceSubsystem::SetDirectionalMicActive(bool bActive)
{
	bDirectionalMicActive = bActive;
	if (!bActive)
	{
		MicTargetActor.Reset();
		MicSignalStrength = 0.f;
		MicScanProgress = 0.f;
		MicInterceptedSubtitle.Empty();
		MicTargetRoleLabel.Empty();
	}
}

void USektorCSurveillanceSubsystem::UpdateDirectionalMic(APlayerController* PC, float DeltaTime)
{
	if (!bDirectionalMicActive || !PC || !GetWorld())
	{
		return;
	}

	FVector CamLoc;
	FRotator CamRot;
	PC->GetPlayerViewPoint(CamLoc, CamRot);
	const FVector CamDir = CamRot.Vector();
	const float CosLimit = FMath::Cos(FMath::DegreesToRadians(DirectionalMicHalfAngleDeg));

	ASektorCInformantNPC* BestNPC = nullptr;
	float BestSignal = 0.f;

	for (const TWeakObjectPtr<ASektorCInformantNPC>& NpcPtr : RegisteredInformants)
	{
		ASektorCInformantNPC* NPC = NpcPtr.Get();
		if (!NPC)
		{
			continue;
		}

		const FVector TargetLoc = NPC->GetActorLocation() + FVector(0.f, 0.f, 130.f);
		const FVector ToTarget = TargetLoc - CamLoc;
		const float Dist = ToTarget.Size();
		if (Dist > DirectionalMicRange || Dist < 50.f)
		{
			continue;
		}

		const float Dot = FVector::DotProduct(CamDir, ToTarget / Dist);
		if (Dot < CosLimit)
		{
			continue;
		}

		const float AngleFactor = FMath::Clamp((Dot - CosLimit) / (1.f - CosLimit), 0.f, 1.f);
		const float DistFactor = FMath::Clamp(1.f - (Dist / DirectionalMicRange) * 0.65f, 0.25f, 1.f);
		const float Signal = AngleFactor * DistFactor;

		if (Signal > BestSignal)
		{
			BestSignal = Signal;
			BestNPC = NPC;
		}
	}

	if (BestNPC)
	{
		MicTargetActor = BestNPC;
		MicSignalStrength = BestSignal;
		MicScanProgress = BestNPC->AdvanceDirectionalMicScan(DeltaTime, BestSignal);
		MicInterceptedSubtitle = BestNPC->GetInterceptedChatter();
		MicTargetRoleLabel = BestNPC->GetMicStatusLabel();

		// Subtle directional audio lock visual beam
		DrawDebugLine(
			GetWorld(),
			CamLoc + CamDir * 60.f - FVector(0.f, 0.f, 12.f),
			BestNPC->GetActorLocation() + FVector(0.f, 0.f, 145.f),
			BestNPC->IsExposed() ? FColor(255, 80, 60) : FColor(70, 235, 255),
			false,
			-1.f,
			0,
			1.2f);
	}
	else
	{
		MicTargetActor.Reset();
		MicSignalStrength = FMath::FInterpTo(MicSignalStrength, 0.08f, DeltaTime, 6.f);
		MicScanProgress = 0.f;
		MicInterceptedSubtitle = TEXT("... Rauschen auf Seebenisch-Band — auf Personen zielen (bis 35 m) ...");
		MicTargetRoleLabel = TEXT("KEIN SIGNAL");
	}
}

void USektorCSurveillanceSubsystem::PushHudAlert(const FString& Message, const FLinearColor& Color, float Duration)
{
	if (!SC_StoryOn_Sub()) { return; } // GE65
	LatestAlertMessage = Message;
	LatestAlertColor = Color;
	LatestAlertTimeRemaining = Duration;
}

void USektorCSurveillanceSubsystem::RegisterCamera(ASektorCSurveillanceCamera* Cam)
{
	if (Cam)
	{
		RegisteredCameras.AddUnique(Cam);
	}
}

void USektorCSurveillanceSubsystem::UnregisterCamera(ASektorCSurveillanceCamera* Cam)
{
	if (Cam)
	{
		RegisteredCameras.Remove(Cam);
	}
}

void USektorCSurveillanceSubsystem::RegisterInformant(ASektorCInformantNPC* Informant)
{
	if (Informant)
	{
		RegisteredInformants.AddUnique(Informant);
	}
}

void USektorCSurveillanceSubsystem::UnregisterInformant(ASektorCInformantNPC* Informant)
{
	if (Informant)
	{
		RegisteredInformants.Remove(Informant);
	}
}

void USektorCSurveillanceSubsystem::NotifyInformantExposed(ASektorCInformantNPC* Informant)
{
	if (!Informant)
	{
		return;
	}

	if (Informant->IsHostileRole())
	{
		ExposedInformantCount++;
		AddCameraScore(250, TEXT("Spitzel/Blockwart per Richtmikrofon enttarnt"));
		PushHudAlert(
			FString::Printf(TEXT("ENTTARNT: %s (%s) · +250 Kamera-Score!"),
				*Informant->GetRoleDisplayName(), *Informant->GetCodename()),
			FLinearColor(1.0f, 0.30f, 0.22f, 1.f),
			5.5f);
	}
	else
	{
		PushHudAlert(
			FString::Printf(TEXT("GEPRÜFT: %s — Harmloser Nachbar, kein Spitzel."), *Informant->GetCodename()),
			FLinearColor(0.32f, 0.88f, 0.45f, 1.f),
			4.0f);
	}
}

void USektorCSurveillanceSubsystem::NotifyCameraAlerting()
{
	if (const UWorld* World = GetWorld())
	{
		LastAlertInputTime = World->GetTimeSeconds();
	}
}

int32 USektorCSurveillanceSubsystem::GetHackedCameraCount() const
{
	int32 Count = 0;
	for (const TWeakObjectPtr<ASektorCSurveillanceCamera>& Ptr : RegisteredCameras)
	{
		if (const ASektorCSurveillanceCamera* Cam = Ptr.Get())
		{
			if (Cam->IsHacked())
			{
				Count++;
			}
		}
	}
	return Count;
}

int32 USektorCSurveillanceSubsystem::GetTotalHostileInformantCount() const
{
	int32 Count = 0;
	for (const TWeakObjectPtr<ASektorCInformantNPC>& Ptr : RegisteredInformants)
	{
		if (const ASektorCInformantNPC* NPC = Ptr.Get())
		{
			if (NPC->IsHostileRole())
			{
				Count++;
			}
		}
	}
	return Count;
}
