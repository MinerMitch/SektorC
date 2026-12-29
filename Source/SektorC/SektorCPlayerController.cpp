#include "SektorCPlayerController.h"

#include "ChaosVehicleMovementComponent.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"
#include "Components/CapsuleComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "SektorCTeleportMenu.h"
#include "EngineUtils.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "InputAction.h"
#include "InputCoreTypes.h"
#include "InputMappingContext.h"
#include "Kismet/GameplayStatics.h"
#include "SektorCInteractable.h"
#include "SektorCInteractableComponent.h"
#include "SektorCMissionSubsystem.h"
#include "SektorCSurveillanceSubsystem.h"
#include "SektorCTraversalComponent.h"
#include "UObject/ConstructorHelpers.h"
#include "WheeledVehiclePawn.h"

ASektorCPlayerController::ASektorCPlayerController()
{
	static ConstructorHelpers::FObjectFinder<UInputAction> InteractObj(TEXT("/Game/Input/Actions/IA_Interact.IA_Interact"));
	if (InteractObj.Succeeded())
	{
		InteractAction = InteractObj.Object;
	}

	static ConstructorHelpers::FObjectFinder<UInputAction> SprintObj(TEXT("/Game/Input/Actions/IA_Sprint.IA_Sprint"));
	if (SprintObj.Succeeded())
	{
		SprintAction = SprintObj.Object;
	}

	static ConstructorHelpers::FObjectFinder<UInputMappingContext> DefaultImcObj(TEXT("/Game/Input/IMC_Default.IMC_Default"));
	if (DefaultImcObj.Succeeded())
	{
		DefaultMappingContext = DefaultImcObj.Object;
	}

	static ConstructorHelpers::FObjectFinder<UInputMappingContext> MouseLookImcObj(TEXT("/Game/Input/IMC_MouseLook.IMC_MouseLook"));
	if (MouseLookImcObj.Succeeded())
	{
		MouseLookMappingContext = MouseLookImcObj.Object;
	}

	static ConstructorHelpers::FObjectFinder<UInputMappingContext> VehicleImcObj(TEXT("/Game/VehicleTemplate/Input/IMC_Vehicle_Default.IMC_Vehicle_Default"));
	if (VehicleImcObj.Succeeded())
	{
		VehicleMappingContext = VehicleImcObj.Object;
	}

	static ConstructorHelpers::FObjectFinder<UInputMappingContext> VehicleMouseLookImcObj(TEXT("/Game/VehicleTemplate/Input/IMC_Vehicle_MouseLook.IMC_Vehicle_MouseLook"));
	if (VehicleMouseLookImcObj.Succeeded())
	{
		VehicleMouseLookMappingContext = VehicleMouseLookImcObj.Object;
	}
}

void ASektorCPlayerController::BeginPlay()
{
	Super::BeginPlay();
	ApplyMappingContextsForPawn(GetPawn());
	EnsureTraversalOnCharacter(GetPawn());

	if (UWorld* World = GetWorld())
	{
		for (TActorIterator<AWheeledVehiclePawn> It(World); It; ++It)
		{
			ApplyGTA5VehiclePhysics(*It);
		}

		if (World->IsGameWorld())
		{
			if (USektorCMissionSubsystem* Mission = World->GetSubsystem<USektorCMissionSubsystem>())
			{
				Mission->EnsureStartMissionForPlayer(this);
			}
		}
	}

	RefreshInteractFocus();
	EnsureTeleportDestinations();
}

void ASektorCPlayerController::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	CloseTeleportMenu();
	TeleportMenuWidget.Reset();
	Super::EndPlay(EndPlayReason);
}

void ASektorCPlayerController::PlayerTick(float DeltaTime)
{
	Super::PlayerTick(DeltaTime);

	if (bMicKeyHeld)
	{
		if (UWorld* World = GetWorld())
		{
			if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
			{
				Sub->UpdateDirectionalMic(this, DeltaTime);
			}
		}
	}

	InteractFocusTimer += DeltaTime;
	if (InteractFocusTimer >= 0.08f)
	{
		InteractFocusTimer = 0.f;
		RefreshInteractFocus();
	}
}

void ASektorCPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();

	if (UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(InputComponent))
	{
		if (InteractAction)
		{
			EIC->BindAction(InteractAction, ETriggerEvent::Started, this, &ASektorCPlayerController::HandleInteract);
		}
		if (SprintAction)
		{
			EIC->BindAction(SprintAction, ETriggerEvent::Started, this, &ASektorCPlayerController::HandleSprintStart);
			EIC->BindAction(SprintAction, ETriggerEvent::Completed, this, &ASektorCPlayerController::HandleSprintStop);
			EIC->BindAction(SprintAction, ETriggerEvent::Canceled, this, &ASektorCPlayerController::HandleSprintStop);
		}
	}

	if (InputComponent)
	{
		InputComponent->BindKey(EKeys::E, IE_Pressed, this, &ASektorCPlayerController::HandleInteract);
		InputComponent->BindKey(EKeys::LeftShift, IE_Pressed, this, &ASektorCPlayerController::HandleSprintStart);
		InputComponent->BindKey(EKeys::LeftShift, IE_Released, this, &ASektorCPlayerController::HandleSprintStop);

		// Traversal bindings (non-consuming so SpaceBar still jumps normally when on foot!)
		FInputKeyBinding& GrabBind = InputComponent->BindKey(EKeys::F, IE_Pressed, this, &ASektorCPlayerController::HandleGrab);
		GrabBind.bConsumeInput = false;

		FInputKeyBinding& SpaceBind = InputComponent->BindKey(EKeys::SpaceBar, IE_Pressed, this, &ASektorCPlayerController::HandleSpace);
		SpaceBind.bConsumeInput = false;

		FInputKeyBinding& CReleaseBind = InputComponent->BindKey(EKeys::C, IE_Pressed, this, &ASektorCPlayerController::HandleReleaseOrDive);
		CReleaseBind.bConsumeInput = false;

		FInputKeyBinding& CtrlReleaseBind = InputComponent->BindKey(EKeys::LeftControl, IE_Pressed, this, &ASektorCPlayerController::HandleReleaseOrDive);
		CtrlReleaseBind.bConsumeInput = false;

		// Shadow Protocol & Spitzel/Blockwarte bindings (non-consuming)
		FInputKeyBinding& QBind = InputComponent->BindKey(EKeys::Q, IE_Pressed, this, &ASektorCPlayerController::HandleShadowProtocolToggle);
		QBind.bConsumeInput = false;

		FInputKeyBinding& TBind = InputComponent->BindKey(EKeys::T, IE_Pressed, this, &ASektorCPlayerController::HandleShadowProtocolHack);
		TBind.bConsumeInput = false;

		FInputKeyBinding& GBind = InputComponent->BindKey(EKeys::G, IE_Pressed, this, &ASektorCPlayerController::HandleDeployFalseTrail);
		GBind.bConsumeInput = false;

		FInputKeyBinding& RStartBind = InputComponent->BindKey(EKeys::R, IE_Pressed, this, &ASektorCPlayerController::HandleDirectionalMicStart);
		RStartBind.bConsumeInput = false;
		FInputKeyBinding& RStopBind = InputComponent->BindKey(EKeys::R, IE_Released, this, &ASektorCPlayerController::HandleDirectionalMicStop);
		RStopBind.bConsumeInput = false;

		FInputKeyBinding& RmbStartBind = InputComponent->BindKey(EKeys::RightMouseButton, IE_Pressed, this, &ASektorCPlayerController::HandleDirectionalMicStart);
		RmbStartBind.bConsumeInput = false;
		FInputKeyBinding& RmbStopBind = InputComponent->BindKey(EKeys::RightMouseButton, IE_Released, this, &ASektorCPlayerController::HandleDirectionalMicStop);
		RmbStopBind.bConsumeInput = false;
	}

	// GE130: Auto-Reset neben dem Spieler (R ist bereits mit dem Richtmikrofon belegt)
	if (InputComponent)
	{
		FInputKeyBinding& ResetBind = InputComponent->BindKey(EKeys::F5, IE_Pressed, this, &ASektorCPlayerController::HandleResetPlayerVehicle);
		// GE131: F5 ist im Editor als DebugExec 'viewmode shadercomplexity' belegt -> Eingabe konsumieren
		ResetBind.bConsumeInput = true;

		// Teleportmenue: M ist in C++ und in den IMCs unbelegt (T = Kamera-Hack, F8 = PIE-Eject).
		FInputKeyBinding& TeleportBind = InputComponent->BindKey(EKeys::M, IE_Pressed, this, &ASektorCPlayerController::HandleTeleportMenuToggle);
		TeleportBind.bConsumeInput = true;

		FInputKeyBinding& EscapeBind = InputComponent->BindKey(EKeys::Escape, IE_Pressed, this, &ASektorCPlayerController::HandleTeleportMenuEscape);
		EscapeBind.bConsumeInput = false;
	}
}

void ASektorCPlayerController::OnPossess(APawn* InPawn)
{
	Super::OnPossess(InPawn);
	ApplyMappingContextsForPawn(InPawn);
	EnsureTraversalOnCharacter(InPawn);
	if (AWheeledVehiclePawn* Veh = Cast<AWheeledVehiclePawn>(InPawn))
	{
		LastVehicle = Veh;
		ApplyGTA5VehiclePhysics(Veh);
	}
}

void ASektorCPlayerController::ApplyGTA5VehiclePhysics(AWheeledVehiclePawn* Vehicle)
{
	if (!IsValid(Vehicle))
	{
		return;
	}
	UChaosWheeledVehicleMovementComponent* MoveComp = Cast<UChaosWheeledVehicleMovementComponent>(Vehicle->GetVehicleMovementComponent());
	if (!MoveComp)
	{
		return;
	}

	// Avoid re-applying to the same vehicle once tuned
	static const FName GTATunedTag(TEXT("SektorC_GTA5PhysicsTuned"));
	if (Vehicle->ActorHasTag(GTATunedTag))
	{
		return;
	}
	Vehicle->Tags.Add(GTATunedTag);

	// Planted mass, aero & anti-flip low Center of Mass
	MoveComp->Mass = 1350.f;
	MoveComp->DragCoefficient = 0.34f;
	MoveComp->DownforceCoefficient = 1.15f;
	MoveComp->bEnableCenterOfMassOverride = true;
	MoveComp->CenterOfMassOverride = FVector(10.f, 0.f, -48.f);
	MoveComp->InertiaTensorScale = FVector(1.05f, 1.0f, 0.78f);
	MoveComp->bReverseAsBrake = true;

	// Punchy GTA 5/6 low-end torque curve (snappy 0-60 km/h, natural ~160-175 km/h top speed)
	MoveComp->EngineSetup.MaxTorque = 920.f;
	MoveComp->EngineSetup.MaxRPM = 7200.f;
	MoveComp->EngineSetup.EngineIdleRPM = 950.f;
	MoveComp->EngineSetup.EngineBrakeEffect = 0.35f;
	MoveComp->EngineSetup.EngineRevUpMOI = 1.6f;
	MoveComp->EngineSetup.EngineRevDownRate = 1100.f;
	MoveComp->EngineSetup.TorqueCurve.ExternalCurve = nullptr;
	if (FRichCurve* TCurve = MoveComp->EngineSetup.TorqueCurve.GetRichCurve())
	{
		TCurve->Reset();
		TCurve->AddKey(0.f,    680.f);
		TCurve->AddKey(1000.f, 750.f);
		TCurve->AddKey(2000.f, 850.f);
		TCurve->AddKey(3000.f, 920.f);
		TCurve->AddKey(4400.f, 920.f);
		TCurve->AddKey(5600.f, 830.f);
		TCurve->AddKey(6500.f, 710.f);
		TCurve->AddKey(7200.f, 0.f);
	}

	// AWD 35% front / 65% rear for snappy launches + controllable handbrake powerslides
	MoveComp->DifferentialSetup.DifferentialType = EVehicleDifferential::AllWheelDrive;
	MoveComp->DifferentialSetup.FrontRearSplit = 0.35f;

	// Crisp 6-speed GTA gearbox & instant auto-reverse
	MoveComp->TransmissionSetup.bUseAutomaticGears = true;
	MoveComp->TransmissionSetup.bUseAutoReverse = true;
	MoveComp->TransmissionSetup.FinalRatio = 3.45f;
	MoveComp->TransmissionSetup.ForwardGearRatios = { 3.85f, 2.35f, 1.62f, 1.18f, 0.92f, 0.74f };
	MoveComp->TransmissionSetup.ReverseGearRatios = { 3.60f };
	MoveComp->TransmissionSetup.ChangeUpRPM = 6200.f;
	MoveComp->TransmissionSetup.ChangeDownRPM = 2400.f;
	MoveComp->TransmissionSetup.GearChangeTime = 0.05f;
	MoveComp->TransmissionSetup.TransmissionEfficiency = 0.95f;

	// GTA 5/6 speed-sensitive steering: nimble at city speeds, rock-solid at 100-160 km/h
	MoveComp->SteeringSetup.SteeringType = ESteeringType::AngleRatio;
	MoveComp->SteeringSetup.AngleRatio = 0.80f;
	MoveComp->SteeringSetup.SteeringCurve.ExternalCurve = nullptr;
	if (FRichCurve* SCurve = MoveComp->SteeringSetup.SteeringCurve.GetRichCurve())
	{
		SCurve->Reset();
		SCurve->AddKey(0.f,   1.00f);
		SCurve->AddKey(30.f,  0.85f);
		SCurve->AddKey(60.f,  0.52f);
		SCurve->AddKey(100.f, 0.30f);
		SCurve->AddKey(150.f, 0.18f);
		SCurve->AddKey(200.f, 0.13f);
	}

	MoveComp->RecreatePhysicsState();
}

void ASektorCPlayerController::EnsureTraversalOnCharacter(APawn* InPawn)
{
	ACharacter* Char = Cast<ACharacter>(InPawn);
	if (!Char)
	{
		if (ActiveTraversal.IsValid())
		{
			ActiveTraversal->ForceExitTraversal();
		}
		ActiveTraversal.Reset();
		return;
	}

	USektorCTraversalComponent* Traversal = Char->FindComponentByClass<USektorCTraversalComponent>();
	if (!Traversal)
	{
		Traversal = NewObject<USektorCTraversalComponent>(Char, TEXT("SektorCTraversalComponent"));
		if (Traversal)
		{
			Traversal->RegisterComponent();
		}
	}
	ActiveTraversal = Traversal;
}

void ASektorCPlayerController::ApplyMappingContextsForPawn(APawn* InPawn)
{
	ULocalPlayer* LP = GetLocalPlayer();
	if (!LP || !InPawn)
	{
		return;
	}

	UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(LP);
	if (!Subsystem)
	{
		return;
	}

	if (Cast<AWheeledVehiclePawn>(InPawn))
	{
		if (DefaultMappingContext)
		{
			Subsystem->RemoveMappingContext(DefaultMappingContext);
		}
		if (MouseLookMappingContext)
		{
			Subsystem->RemoveMappingContext(MouseLookMappingContext);
		}
		if (VehicleMappingContext && !Subsystem->HasMappingContext(VehicleMappingContext))
		{
			Subsystem->AddMappingContext(VehicleMappingContext, 0);
		}
		if (VehicleMouseLookMappingContext && !Subsystem->HasMappingContext(VehicleMouseLookMappingContext))
		{
			Subsystem->AddMappingContext(VehicleMouseLookMappingContext, 0);
		}
	}
	else
	{
		if (VehicleMappingContext)
		{
			Subsystem->RemoveMappingContext(VehicleMappingContext);
		}
		if (VehicleMouseLookMappingContext)
		{
			Subsystem->RemoveMappingContext(VehicleMouseLookMappingContext);
		}
		if (DefaultMappingContext && !Subsystem->HasMappingContext(DefaultMappingContext))
		{
			Subsystem->AddMappingContext(DefaultMappingContext, 0);
		}
		if (MouseLookMappingContext && !Subsystem->HasMappingContext(MouseLookMappingContext))
		{
			Subsystem->AddMappingContext(MouseLookMappingContext, 0);
		}
	}
}

void ASektorCPlayerController::HandleGrab()
{
	if (ActiveTraversal.IsValid())
	{
		ActiveTraversal->OnGrabPressed();
	}
}

void ASektorCPlayerController::HandleSpace()
{
	if (ActiveTraversal.IsValid())
	{
		ActiveTraversal->OnSpacePressed();
	}
}

void ASektorCPlayerController::HandleReleaseOrDive()
{
	if (ActiveTraversal.IsValid())
	{
		ActiveTraversal->OnReleaseOrDivePressed();
	}
}

void ASektorCPlayerController::HandleShadowProtocolToggle()
{
	if (UWorld* World = GetWorld())
	{
		if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
		{
			Sub->ToggleShadowProtocolOverlay();
		}
	}
}

void ASektorCPlayerController::HandleShadowProtocolHack()
{
	if (UWorld* World = GetWorld())
	{
		if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
		{
			Sub->TriggerShadowProtocolHack(this);
		}
	}
}

void ASektorCPlayerController::HandleDeployFalseTrail()
{
	if (UWorld* World = GetWorld())
	{
		if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
		{
			Sub->DeployFalseTrail(this);
		}
	}
}

void ASektorCPlayerController::HandleDirectionalMicStart()
{
	bMicKeyHeld = true;
	if (UWorld* World = GetWorld())
	{
		if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
		{
			Sub->SetDirectionalMicActive(true);
		}
	}
}

void ASektorCPlayerController::HandleDirectionalMicStop()
{
	bMicKeyHeld = false;
	if (UWorld* World = GetWorld())
	{
		if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
		{
			Sub->SetDirectionalMicActive(false);
		}
	}
}

void ASektorCPlayerController::HandleInteract()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	const double Now = World->GetTimeSeconds();
	if (Now - LastInteractTime < 0.3)
	{
		return;
	}
	LastInteractTime = Now;

	APawn* CurrentPawn = GetPawn();
	if (!CurrentPawn)
	{
		return;
	}

	RefreshInteractFocus();

	if (AWheeledVehiclePawn* Vehicle = Cast<AWheeledVehiclePawn>(CurrentPawn))
	{
		ExitVehicle(Vehicle);
		return;
	}

	if (ACharacter* Char = Cast<ACharacter>(CurrentPawn))
	{
		if (bActiveInteractIsVehicle)
		{
			if (AWheeledVehiclePawn* Vehicle = ActiveInteractVehicle.Get())
			{
				EnterVehicle(Vehicle, Char);
			}
			return;
		}

		if (AActor* Target = ActiveInteractActor.Get())
		{
			if (Target->GetClass()->ImplementsInterface(USektorCInteractable::StaticClass())
				&& ISektorCInteractable::Execute_CanInteract(Target, this))
			{
				ISektorCInteractable::Execute_ExecuteInteract(Target, this);
				return;
			}

			if (USektorCInteractableComponent* Comp = Target->FindComponentByClass<USektorCInteractableComponent>())
			{
				if (ISektorCInteractable::Execute_CanInteract(Comp, this))
				{
					ISektorCInteractable::Execute_ExecuteInteract(Comp, this);
				}
			}
		}
	}
}

void ASektorCPlayerController::HandleSprintStart()
{
	if (ACharacter* Char = Cast<ACharacter>(GetPawn()))
	{
		if (UCharacterMovementComponent* CMC = Char->GetCharacterMovement())
		{
			CMC->MaxWalkSpeed = SprintSpeed;
		}
	}
}

void ASektorCPlayerController::HandleSprintStop()
{
	if (ACharacter* Char = Cast<ACharacter>(GetPawn()))
	{
		if (UCharacterMovementComponent* CMC = Char->GetCharacterMovement())
		{
			CMC->MaxWalkSpeed = WalkSpeed;
		}
	}
}

void ASektorCPlayerController::HandleResetPlayerVehicle()
{
	ResetPlayerVehicle();
}

void ASektorCPlayerController::HandleTeleportMenuToggle()
{
	ToggleTeleportMenu();
}

void ASektorCPlayerController::HandleTeleportMenuEscape()
{
	if (bTeleportMenuOpen)
	{
		CloseTeleportMenu();
	}
}

void ASektorCPlayerController::EnsureTeleportDestinations()
{
	if (TeleportDestinations.Num() == 6)
	{
		return;
	}

	TeleportDestinations.Reset();

	auto AddDest = [this](const TCHAR* Name, const TCHAR* Sub, const FVector& Loc, float Yaw)
	{
		FSektorCTeleportDestination Dest;
		Dest.DisplayName = Name;
		Dest.Subtitle = Sub;
		Dest.Location = Loc;
		Dest.Yaw = Yaw;
		TeleportDestinations.Add(Dest);
	};

	// Koordinaten per Line-Trace in L_Schlossberg verifiziert (Asphalt, frei, Fahrbahn-Yaw).
	AddDest(TEXT("Autobahnkreuz (Kreuz Chemnitz)"), TEXT("Gerade Autobahnspur am Kreuz Chemnitz"), FVector(-480000.f, -108000.f, 2423.51f), 0.f);
	AddDest(TEXT("Chemnitz – Schlossberg (Salzstraße 37)"), TEXT("Salzstraße nahe dem Startpunkt"), FVector(-16279.9f, -7156.4f, 1925.99f), 148.f);
	AddDest(TEXT("Chemnitz – Nord-West (NWO)"), TEXT("Hauptstraße in Chemnitz Nord-West"), FVector(25000.f, -130000.f, 528.66f), 70.f);
	AddDest(TEXT("Chemnitz – West"), TEXT("Hauptstraße in Chemnitz-West"), FVector(-314000.f, -156000.f, 2995.72f), 15.f);
	AddDest(TEXT("Chemnitz – Süd"), TEXT("Hauptstraße in Chemnitz-Süd"), FVector(149000.f, 155000.f, 1677.47f), 0.f);
	AddDest(TEXT("Leipzig – Süd (Völkerschlachtdenkmal)"), TEXT("Hauptstraße nahe dem Völkerschlachtdenkmal"), FVector(74000.f, -1822500.f, 16.91f), 40.f);
}

void ASektorCPlayerController::ApplyTeleportInputMode(bool bMenuOpen)
{
	if (bMenuOpen)
	{
		bShowMouseCursor = true;
		FInputModeGameAndUI Mode;
		Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
		Mode.SetHideCursorDuringCapture(false);
		if (TeleportMenuWidget.IsValid())
		{
			Mode.SetWidgetToFocus(TeleportMenuWidget);
		}
		SetInputMode(Mode);
	}
	else
	{
		bShowMouseCursor = false;
		SetInputMode(FInputModeGameOnly());
	}
}

void ASektorCPlayerController::ToggleTeleportMenu()
{
	if (bTeleportMenuOpen)
	{
		CloseTeleportMenu();
	}
	else
	{
		OpenTeleportMenu();
	}
}

void ASektorCPlayerController::OpenTeleportMenu()
{
	if (bTeleportMenuOpen)
	{
		return;
	}

	EnsureTeleportDestinations();

	if (!GEngine || !GEngine->GameViewport)
	{
		return;
	}

	if (!TeleportMenuWidget.IsValid())
	{
		TeleportMenuWidget = SNew(SSektorCTeleportMenu)
			.OwnerController(this);
	}

	if (!bTeleportWidgetAdded)
	{
		GEngine->GameViewport->AddViewportWidgetContent(TeleportMenuWidget.ToSharedRef(), 100);
		bTeleportWidgetAdded = true;
	}

	bTeleportMenuOpen = true;
	ApplyTeleportInputMode(true);
}

void ASektorCPlayerController::CloseTeleportMenu()
{
	if (bTeleportWidgetAdded && TeleportMenuWidget.IsValid() && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(TeleportMenuWidget.ToSharedRef());
	}
	bTeleportWidgetAdded = false;
	bTeleportMenuOpen = false;

	if (IsLocalController())
	{
		ApplyTeleportInputMode(false);
	}
}

float ASektorCPlayerController::TraceTeleportGroundZ(const FVector& Target, const TArray<AActor*>& IgnoreActors) const
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return Target.Z;
	}

	FCollisionQueryParams Params(SCENE_QUERY_STAT(SektorCTeleportGround), false);
	for (AActor* Ignored : IgnoreActors)
	{
		if (IsValid(Ignored))
		{
			Params.AddIgnoredActor(Ignored);
		}
	}

	const FVector Start(Target.X, Target.Y, Target.Z + 1500.f);
	const FVector End(Target.X, Target.Y, Target.Z - 3000.f);
	FHitResult Hit;
	if (World->LineTraceSingleByChannel(Hit, Start, End, ECC_WorldStatic, Params)
		|| World->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Params))
	{
		return Hit.ImpactPoint.Z;
	}
	return Target.Z;
}

void ASektorCPlayerController::ZeroVehiclePhysics(AWheeledVehiclePawn* Vehicle) const
{
	if (!IsValid(Vehicle))
	{
		return;
	}

	if (USkeletalMeshComponent* Mesh = Vehicle->GetMesh())
	{
		Mesh->SetPhysicsLinearVelocity(FVector::ZeroVector);
		Mesh->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	}
	if (UPrimitiveComponent* RootPrim = Cast<UPrimitiveComponent>(Vehicle->GetRootComponent()))
	{
		RootPrim->SetPhysicsLinearVelocity(FVector::ZeroVector);
		RootPrim->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	}

	TInlineComponentArray<UPrimitiveComponent*> Prims(Vehicle);
	for (UPrimitiveComponent* Prim : Prims)
	{
		if (Prim && Prim->IsSimulatingPhysics())
		{
			Prim->SetAllPhysicsLinearVelocity(FVector::ZeroVector);
			Prim->SetAllPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
		}
	}
}

AWheeledVehiclePawn* ASektorCPlayerController::FindPlayerVehicleForTeleport() const
{
	UWorld* World = GetWorld();
	APawn* CurrentPawn = GetPawn();
	if (!World || !CurrentPawn)
	{
		return nullptr;
	}

	auto IsPlayerVehicle = [](const AWheeledVehiclePawn* Veh) -> bool
	{
		if (!IsValid(Veh))
		{
			return false;
		}
		const FString ClassName = Veh->GetClass()->GetName();
		if (ClassName.Contains(TEXT("Traffic")))
		{
			return false;
		}
		const FString Label = Veh->GetActorNameOrLabel();
		auto Match = [&](const TCHAR* Key) { return ClassName.Contains(Key) || Label.Contains(Key); };
		return Match(TEXT("Offroad_Patrol")) || Match(TEXT("VehicleAdvSportsCar"))
			|| Match(TEXT("Offroad_Salzstrasse37")) || Match(TEXT("Auto_Salzstrasse37"));
	};

	if (AWheeledVehiclePawn* Driven = Cast<AWheeledVehiclePawn>(CurrentPawn))
	{
		return Driven;
	}
	if (LastVehicle.IsValid() && IsPlayerVehicle(LastVehicle.Get()))
	{
		return LastVehicle.Get();
	}

	AWheeledVehiclePawn* Best = nullptr;
	float BestDistSq = TNumericLimits<float>::Max();
	for (TActorIterator<AWheeledVehiclePawn> It(World); It; ++It)
	{
		AWheeledVehiclePawn* Veh = *It;
		if (!IsPlayerVehicle(Veh))
		{
			continue;
		}
		const float DistSq = FVector::DistSquared(CurrentPawn->GetActorLocation(), Veh->GetActorLocation());
		if (DistSq < BestDistSq)
		{
			BestDistSq = DistSq;
			Best = Veh;
		}
	}
	return Best;
}

void ASektorCPlayerController::TeleportVehicleTo(AWheeledVehiclePawn* Vehicle, const FVector& Location, float Yaw)
{
	if (!IsValid(Vehicle))
	{
		return;
	}

	if (UChaosVehicleMovementComponent* MoveComp = Vehicle->GetVehicleMovementComponent())
	{
		MoveComp->SetThrottleInput(0.f);
		MoveComp->SetBrakeInput(0.f);
		MoveComp->SetSteeringInput(0.f);
		MoveComp->SetHandbrakeInput(false);
	}

	ZeroVehiclePhysics(Vehicle);
	Vehicle->SetActorLocationAndRotation(Location, FRotator(0.f, Yaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
	ZeroVehiclePhysics(Vehicle);
}

void ASektorCPlayerController::TeleportToIndex(int32 DestinationIndex)
{
	EnsureTeleportDestinations();
	if (!TeleportDestinations.IsValidIndex(DestinationIndex))
	{
		UE_LOG(LogTemp, Warning, TEXT("TeleportToIndex: ungueltiger Index %d"), DestinationIndex);
		return;
	}

	UWorld* World = GetWorld();
	APawn* CurrentPawn = GetPawn();
	if (!World || !CurrentPawn)
	{
		return;
	}

	const FSektorCTeleportDestination& Dest = TeleportDestinations[DestinationIndex];

	TArray<AActor*> IgnoreActors;
	IgnoreActors.Add(CurrentPawn);
	if (SavedCharacter.IsValid())
	{
		IgnoreActors.Add(SavedCharacter.Get());
	}
	if (AWheeledVehiclePawn* KnownVehicle = FindPlayerVehicleForTeleport())
	{
		IgnoreActors.Add(KnownVehicle);
	}

	const float GroundZ = TraceTeleportGroundZ(Dest.Location, IgnoreActors);
	const FRotator DestRot(0.f, Dest.Yaw, 0.f);

	if (IsDrivingVehicle())
	{
		AWheeledVehiclePawn* Vehicle = Cast<AWheeledVehiclePawn>(CurrentPawn);
		const FVector VehTarget(Dest.Location.X, Dest.Location.Y, GroundZ + 22.f);
		TeleportVehicleTo(Vehicle, VehTarget, Dest.Yaw);
		SetControlRotation(DestRot);
		if (SavedCharacter.IsValid())
		{
			SavedCharacter->SetActorRotation(DestRot);
		}
	}
	else
	{
		const FVector FootTarget(Dest.Location.X, Dest.Location.Y, GroundZ + 100.f);
		if (ACharacter* Char = Cast<ACharacter>(CurrentPawn))
		{
			if (UCharacterMovementComponent* CMC = Char->GetCharacterMovement())
			{
				CMC->StopMovementImmediately();
			}
			Char->SetActorLocationAndRotation(FootTarget, DestRot, false, nullptr, ETeleportType::TeleportPhysics);
			if (UCharacterMovementComponent* CMC = Char->GetCharacterMovement())
			{
				CMC->StopMovementImmediately();
				CMC->Velocity = FVector::ZeroVector;
			}
		}
		else
		{
			CurrentPawn->SetActorLocationAndRotation(FootTarget, DestRot, false, nullptr, ETeleportType::TeleportPhysics);
		}
		SetControlRotation(DestRot);

		if (AWheeledVehiclePawn* Vehicle = FindPlayerVehicleForTeleport())
		{
			const FRotationMatrix YawMat(DestRot);
			const FVector Right = YawMat.GetUnitAxis(EAxis::Y);
			const FVector SideOffsets[] = { Right * 380.f, -Right * 380.f };

			FVector CarXY = FVector(Dest.Location.X, Dest.Location.Y, Dest.Location.Z) + SideOffsets[0];
			float CarGroundZ = TraceTeleportGroundZ(FVector(CarXY.X, CarXY.Y, Dest.Location.Z), IgnoreActors);
			for (const FVector& Off : SideOffsets)
			{
				const FVector Candidate(Dest.Location.X + Off.X, Dest.Location.Y + Off.Y, Dest.Location.Z);
				const float CandidateZ = TraceTeleportGroundZ(Candidate, IgnoreActors);
				if (FMath::Abs(CandidateZ - GroundZ) <= 80.f)
				{
					CarXY = Candidate;
					CarGroundZ = CandidateZ;
					break;
				}
			}

			const FVector CarTarget(CarXY.X, CarXY.Y, CarGroundZ + 22.f);
			TeleportVehicleTo(Vehicle, CarTarget, Dest.Yaw);
			LastVehicle = Vehicle;
		}
	}

	UE_LOG(LogTemp, Log, TEXT("TeleportToIndex %d -> %s GroundZ=%.1f Driving=%d"),
		DestinationIndex, *Dest.DisplayName, GroundZ, IsDrivingVehicle() ? 1 : 0);

	CloseTeleportMenu();
}

void ASektorCPlayerController::ResetPlayerVehicle()
{
	UWorld* World = GetWorld();
	APawn* CurrentPawn = GetPawn();
	if (!World || !CurrentPawn)
	{
		return;
	}

	auto IsPlayerVehicle = [](const AWheeledVehiclePawn* Veh) -> bool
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
	};

	const bool bInVehicle = Cast<AWheeledVehiclePawn>(CurrentPawn) != nullptr;

	// 1) Ziel-Auto bestimmen: das aktuell gefahrene, sonst das zuletzt gefahrene, sonst das naechstgelegene Spieler-Auto
	AWheeledVehiclePawn* Vehicle = Cast<AWheeledVehiclePawn>(CurrentPawn);
	if (!Vehicle && LastVehicle.IsValid() && IsPlayerVehicle(LastVehicle.Get()))
	{
		Vehicle = LastVehicle.Get();
	}
	if (!Vehicle)
	{
		float BestDistSq = TNumericLimits<float>::Max();
		for (TActorIterator<AWheeledVehiclePawn> It(World); It; ++It)
		{
			AWheeledVehiclePawn* Veh = *It;
			if (!IsPlayerVehicle(Veh))
			{
				continue;
			}
			const float DistSq = FVector::DistSquared(CurrentPawn->GetActorLocation(), Veh->GetActorLocation());
			if (DistSq < BestDistSq)
			{
				BestDistSq = DistSq;
				Vehicle = Veh;
			}
		}
	}
	if (!Vehicle)
	{
		UE_LOG(LogTemp, Warning, TEXT("GE130 AutoReset: kein Spieler-Auto gefunden"));
		return;
	}

	// 2) Bezugspunkt: Spieler (zu Fuss) bzw. das Auto selbst, wenn der Spieler drin sitzt
	const AActor* RefActor = CurrentPawn;
	if (bInVehicle && SavedCharacter.IsValid())
	{
		// Charakter ist im Auto versteckt/attached -> Auto selbst ist der Bezug
		RefActor = CurrentPawn;
	}
	const FVector RefLoc = RefActor->GetActorLocation();
	float RefYaw = RefActor->GetActorRotation().Yaw;
	if (!bInVehicle)
	{
		RefYaw = GetControlRotation().Yaw; // Blickrichtung des Spielers zu Fuss
	}
	const FRotator YawRot(0.f, RefYaw, 0.f);
	const FVector Fwd = FRotationMatrix(YawRot).GetUnitAxis(EAxis::X);
	const FVector Right = FRotationMatrix(YawRot).GetUnitAxis(EAxis::Y);

	// Fahrzeuggroesse aus dem Fahrzeug-Mesh (Actor-Bounds enthalten Kamera-Frustums)
	float HalfHeight = 80.f;
	float Footprint = 280.f;
	float PivotToBottom = 30.f;
	USkeletalMeshComponent* VehMesh = Vehicle->GetMesh();
	if (VehMesh)
	{
		const FBoxSphereBounds LocalBounds = VehMesh->GetLocalBounds();
		FVector Origin = LocalBounds.Origin;
		FVector Extent = LocalBounds.BoxExtent;
		const FVector Scale = VehMesh->GetComponentScale().GetAbs();
		Extent *= Scale;
		Origin *= Scale;
		HalfHeight = FMath::Max(Extent.Z, 40.f);
		Footprint = FMath::Max(FMath::Max(Extent.X, Extent.Y), 150.f);
		// Abstand Pivot -> Unterkante (Mesh ist Root, lokale Bounds relativ zum Pivot)
		PivotToBottom = FMath::Clamp(-(Origin.Z - Extent.Z), -50.f, 150.f);
	}

	FCollisionQueryParams Params(SCENE_QUERY_STAT(SektorCVehicleReset), false);
	Params.AddIgnoredActor(Vehicle);
	Params.AddIgnoredActor(CurrentPawn);
	if (SavedCharacter.IsValid())
	{
		Params.AddIgnoredActor(SavedCharacter.Get());
	}

	// 3) Kandidaten neben dem Spieler: rechts, links, vorne-rechts, vorne-links, vorne, hinten
	const float Side = FMath::Max(380.f, Footprint + 120.f);
	const FVector Candidates[] = {
		Right * Side,
		-Right * Side,
		(Fwd * 0.7f + Right * 0.7f).GetSafeNormal() * (Side + 20.f),
		(Fwd * 0.7f - Right * 0.7f).GetSafeNormal() * (Side + 20.f),
		Fwd * (Side + 120.f),
		-Fwd * (Side + 120.f),
		Right * (Side + 250.f),
		-Right * (Side + 250.f)
	};

	bool bFound = false;
	FVector Target = FVector::ZeroVector;
	for (const FVector& Off : Candidates)
	{
		const FVector XY = RefLoc + Off;
		const FVector Start(XY.X, XY.Y, RefLoc.Z + 600.f);
		const FVector End(XY.X, XY.Y, RefLoc.Z - 1500.f);
		FHitResult Hit;
		if (!World->LineTraceSingleByChannel(Hit, Start, End, ECC_WorldStatic, Params))
		{
			continue;
		}
		if (Hit.ImpactNormal.Z < 0.7f)
		{
			continue; // zu steil
		}
		const float GroundZ = Hit.ImpactPoint.Z;
		const float PivotZ = GroundZ + PivotToBottom + 35.f;

		// Freiraum pruefen: Box in Fahrzeuggroesse ueber dem Boden darf nichts blockieren
		const float BoxHalfZ = FMath::Max(HalfHeight - 5.f, 30.f);
		const FVector BoxCenter(XY.X, XY.Y, GroundZ + 25.f + BoxHalfZ);
		const FCollisionShape Box = FCollisionShape::MakeBox(FVector(Footprint * 0.95f, Footprint * 0.75f, BoxHalfZ));
		if (World->OverlapBlockingTestByChannel(BoxCenter, YawRot.Quaternion(), ECC_WorldStatic, Box, Params)
			|| World->OverlapBlockingTestByChannel(BoxCenter, YawRot.Quaternion(), ECC_Vehicle, Box, Params)
			|| World->OverlapBlockingTestByChannel(BoxCenter, YawRot.Quaternion(), ECC_Pawn, Box, Params))
		{
			continue;
		}

		// Kein Dach/Bruecke direkt darueber und keine Wand zwischen Spieler und Ziel
		FHitResult WallHit;
		const FVector FromRef(RefLoc.X, RefLoc.Y, GroundZ + HalfHeight + 40.f);
		if (World->LineTraceSingleByChannel(WallHit, FromRef, BoxCenter, ECC_WorldStatic, Params))
		{
			continue;
		}

		Target = FVector(XY.X, XY.Y, PivotZ);
		bFound = true;
		break;
	}

	if (!bFound)
	{
		// Fallback: rechts neben dem Spieler, Boden per Trace, sonst Spielerhoehe
		const FVector XY = RefLoc + Right * Side;
		FHitResult Hit;
		float GroundZ = RefLoc.Z - 90.f;
		if (World->LineTraceSingleByChannel(Hit, FVector(XY.X, XY.Y, RefLoc.Z + 600.f), FVector(XY.X, XY.Y, RefLoc.Z - 1500.f), ECC_WorldStatic, Params))
		{
			GroundZ = Hit.ImpactPoint.Z;
		}
		Target = FVector(XY.X, XY.Y, GroundZ + PivotToBottom + 60.f);
	}

	// 4) Eingaben neutralisieren, aufrecht + ausgerichtet absetzen, Geschwindigkeiten nullen
	if (UChaosVehicleMovementComponent* MoveComp = Vehicle->GetVehicleMovementComponent())
	{
		MoveComp->SetThrottleInput(0.f);
		MoveComp->SetBrakeInput(0.f);
		MoveComp->SetSteeringInput(0.f);
		MoveComp->SetHandbrakeInput(false);
	}

	Vehicle->SetActorLocationAndRotation(Target, FRotator(0.f, RefYaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);

	TInlineComponentArray<UPrimitiveComponent*> Prims(Vehicle);
	for (UPrimitiveComponent* Prim : Prims)
	{
		if (Prim && Prim->IsSimulatingPhysics())
		{
			Prim->SetAllPhysicsLinearVelocity(FVector::ZeroVector);
			Prim->SetAllPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
			Prim->WakeAllRigidBodies();
		}
	}

	UE_LOG(LogTemp, Log, TEXT("GE130 AutoReset: %s -> %s Yaw=%.1f inVehicle=%d found=%d"), *Vehicle->GetActorNameOrLabel(), *Target.ToString(), RefYaw, bInVehicle ? 1 : 0, bFound ? 1 : 0);
	if (GEngine)
	{
		GEngine->AddOnScreenDebugMessage(-1, 2.5f, FColor::Green, FString::Printf(TEXT("Auto zurueckgesetzt: %s"), *Vehicle->GetActorNameOrLabel()));
	}
}

bool ASektorCPlayerController::IsDrivingVehicle() const
{
	return Cast<AWheeledVehiclePawn>(GetPawn()) != nullptr;
}

FText ASektorCPlayerController::PrefixInteractKey(const FText& Prompt)
{
	const FString Raw = Prompt.ToString();
	if (Raw.StartsWith(TEXT("[E]")))
	{
		return Prompt;
	}
	return FText::FromString(FString::Printf(TEXT("[E] %s"), *Raw));
}

FText ASektorCPlayerController::BuildVehicleEnterPrompt(const AWheeledVehiclePawn* Vehicle) const
{
	FString Label = TEXT("Fahrzeug");
	if (Vehicle)
	{
		const FString ClassName = Vehicle->GetClass()->GetName();
		const FString VehicleLabel = Vehicle->GetActorNameOrLabel();
		auto Match = [&](const TCHAR* Key) { return ClassName.Contains(Key) || VehicleLabel.Contains(Key); };
		if (Match(TEXT("VehicleAdvSportsCar")))
		{
			Label = TEXT("Sportwagen");
		}
		else if (Match(TEXT("Offroad_Patrol")))
		{
			Label = TEXT("Streife");
		}
		else if (Match(TEXT("Salzstrasse37")))
		{
			Label = TEXT("Einsatzfahrzeug");
		}
	}
	return FText::FromString(FString::Printf(TEXT("[E] Einsteigen (%s)"), *Label));
}

void ASektorCPlayerController::ClearInteractFocus()
{
	bHasActiveInteractPrompt = false;
	bActiveInteractIsVehicle = false;
	ActiveInteractActor.Reset();
	ActiveInteractVehicle.Reset();
	ActiveInteractPrompt = FText::GetEmpty();
	ActiveInteractWorldLocation = FVector::ZeroVector;
}

void ASektorCPlayerController::RefreshInteractFocus()
{
	UWorld* World = GetWorld();
	APawn* CurrentPawn = GetPawn();
	if (!World || !CurrentPawn)
	{
		ClearInteractFocus();
		return;
	}

	if (AWheeledVehiclePawn* Driven = Cast<AWheeledVehiclePawn>(CurrentPawn))
	{
		bHasActiveInteractPrompt = true;
		bActiveInteractIsVehicle = false;
		ActiveInteractActor.Reset();
		ActiveInteractVehicle = Driven;
		ActiveInteractPrompt = FText::FromString(TEXT("[E] Aussteigen"));
		ActiveInteractWorldLocation = Driven->GetActorLocation();
		return;
	}

	ACharacter* Char = Cast<ACharacter>(CurrentPawn);
	if (!Char)
	{
		ClearInteractFocus();
		return;
	}

	const FVector Origin = Char->GetActorLocation();
	FVector ViewLoc = Origin;
	FRotator ViewRot = GetControlRotation();
	GetPlayerViewPoint(ViewLoc, ViewRot);
	const FVector ViewFwd = ViewRot.Vector();

	AActor* BestActor = nullptr;
	AWheeledVehiclePawn* BestVehicle = nullptr;
	FText BestPrompt;
	FVector BestLocation = FVector::ZeroVector;
	float BestScore = TNumericLimits<float>::Max();
	bool bBestIsVehicle = false;

	auto ScoreTarget = [&](float Dist, float Radius, const FVector& TargetLoc, int32 Priority) -> float
	{
		const FVector ToTarget = (TargetLoc - ViewLoc).GetSafeNormal();
		const float ViewDot = FVector::DotProduct(ViewFwd, ToTarget);
		const float DistNorm = Dist / FMath::Max(Radius, 1.f);
		return DistNorm * 1.20f - FMath::Clamp(ViewDot, -0.15f, 1.f) * 0.38f - static_cast<float>(Priority) * 0.045f;
	};

	for (TActorIterator<AActor> It(World); It; ++It)
	{
		AActor* Actor = *It;
		if (!IsValid(Actor) || Actor == Char || Actor->IsHidden())
		{
			continue;
		}
		if (Cast<AWheeledVehiclePawn>(Actor))
		{
			continue;
		}

		USektorCInteractableComponent* Comp = Actor->FindComponentByClass<USektorCInteractableComponent>();
		const bool bHasInterface = Actor->GetClass()->ImplementsInterface(USektorCInteractable::StaticClass());
		if (!Comp && !bHasInterface)
		{
			continue;
		}

		const bool bCan = bHasInterface
			? ISektorCInteractable::Execute_CanInteract(Actor, this)
			: ISektorCInteractable::Execute_CanInteract(Comp, this);
		if (!bCan)
		{
			continue;
		}

		const float Radius = Comp ? Comp->InteractionRadius : 280.f;
		const FVector TargetLoc = bHasInterface
			? ISektorCInteractable::Execute_GetInteractionWorldLocation(Actor)
			: ISektorCInteractable::Execute_GetInteractionWorldLocation(Comp);
		const float Dist = FVector::Dist(Origin, TargetLoc);
		if (Dist > Radius)
		{
			continue;
		}

		const int32 Priority = Comp ? Comp->Priority : 0;
		const float Score = ScoreTarget(Dist, Radius, TargetLoc, Priority);
		if (Score < BestScore)
		{
			BestScore = Score;
			BestActor = Actor;
			BestVehicle = nullptr;
			bBestIsVehicle = false;
			BestLocation = TargetLoc;
			const FText RawPrompt = bHasInterface
				? ISektorCInteractable::Execute_GetInteractionPrompt(Actor, this)
				: ISektorCInteractable::Execute_GetInteractionPrompt(Comp, this);
			BestPrompt = PrefixInteractKey(RawPrompt);
		}
	}

	const float EnterRadiusSq = VehicleEnterRadius * VehicleEnterRadius;
	for (TActorIterator<AWheeledVehiclePawn> It(World); It; ++It)
	{
		AWheeledVehiclePawn* Veh = *It;
		if (!IsValid(Veh) || Veh == CurrentPawn)
		{
			continue;
		}
		const FVector VehLoc = Veh->GetActorLocation();
		const float DistSq = FVector::DistSquared(Origin, VehLoc);
		if (DistSq > EnterRadiusSq)
		{
			continue;
		}
		const float Dist = FMath::Sqrt(DistSq);
		const float Score = ScoreTarget(Dist, VehicleEnterRadius, VehLoc, 2);
		if (Score < BestScore)
		{
			BestScore = Score;
			BestActor = Veh;
			BestVehicle = Veh;
			bBestIsVehicle = true;
			BestLocation = VehLoc;
			BestPrompt = BuildVehicleEnterPrompt(Veh);
		}
	}

	if (!BestActor && !BestVehicle)
	{
		ClearInteractFocus();
		return;
	}

	bHasActiveInteractPrompt = true;
	bActiveInteractIsVehicle = bBestIsVehicle;
	ActiveInteractActor = BestActor;
	ActiveInteractVehicle = BestVehicle;
	ActiveInteractPrompt = BestPrompt;
	ActiveInteractWorldLocation = BestLocation;
}

void ASektorCPlayerController::BlendViewToPawn(APawn* NewPawn)
{
	if (!NewPawn)
	{
		return;
	}

	const float BlendTime = FMath::Clamp(VehicleCameraBlendTime, 0.35f, 0.45f);
	bAutoManageActiveCameraTarget = false;
	Possess(NewPawn);
	bAutoManageActiveCameraTarget = true;
	SetViewTargetWithBlend(NewPawn, BlendTime, EViewTargetBlendFunction::VTBlend_Cubic, 0.f, false);
}

void ASektorCPlayerController::ApplyVehicleParkedState(AWheeledVehiclePawn* Vehicle, bool bParked)
{
	if (!IsValid(Vehicle))
	{
		return;
	}
	if (UChaosVehicleMovementComponent* MoveComp = Vehicle->GetVehicleMovementComponent())
	{
		MoveComp->SetThrottleInput(0.f);
		MoveComp->SetSteeringInput(0.f);
		MoveComp->SetBrakeInput(bParked ? 1.f : 0.f);
		MoveComp->SetHandbrakeInput(bParked);
	}
}

void ASektorCPlayerController::EnterVehicle(AWheeledVehiclePawn* Vehicle, ACharacter* Char)
{
	if (!IsValid(Vehicle) || !IsValid(Char))
	{
		return;
	}

	if (ActiveTraversal.IsValid())
	{
		ActiveTraversal->ForceExitTraversal();
	}

	SavedCharacter = Char;

	if (UCharacterMovementComponent* CMC = Char->GetCharacterMovement())
	{
		CMC->StopMovementImmediately();
		CMC->DisableMovement();
	}
	Char->SetActorEnableCollision(false);
	Char->SetActorHiddenInGame(true);
	Char->AttachToActor(Vehicle, FAttachmentTransformRules::SnapToTargetNotIncludingScale);

	ApplyGTA5VehiclePhysics(Vehicle);
	ApplyVehicleParkedState(Vehicle, false);

	BlendViewToPawn(Vehicle);
	LastVehicle = Vehicle;

	if (UWorld* World = GetWorld())
	{
		if (USektorCMissionSubsystem* Mission = World->GetSubsystem<USektorCMissionSubsystem>())
		{
			Mission->NotifyPlayerEnteredVehicle();
		}
	}

	RefreshInteractFocus();
}

bool ASektorCPlayerController::IsExitCandidateSafe(AWheeledVehiclePawn* Vehicle, ACharacter* Char, const FVector& CandidateXY, float ProbeZ, FVector& OutLocation) const
{
	UWorld* World = GetWorld();
	if (!World || !Vehicle)
	{
		return false;
	}

	float CapsuleRadius = 34.f;
	float CapsuleHalfHeight = 88.f;
	if (Char)
	{
		if (UCapsuleComponent* Capsule = Char->GetCapsuleComponent())
		{
			CapsuleRadius = Capsule->GetScaledCapsuleRadius();
			CapsuleHalfHeight = Capsule->GetScaledCapsuleHalfHeight();
		}
	}

	FCollisionQueryParams Params(SCENE_QUERY_STAT(SektorCVehicleExit), false);
	Params.AddIgnoredActor(Vehicle);
	if (Char)
	{
		Params.AddIgnoredActor(Char);
	}

	const FVector TraceStart(CandidateXY.X, CandidateXY.Y, ProbeZ + 220.f);
	const FVector TraceEnd(CandidateXY.X, CandidateXY.Y, ProbeZ - 420.f);
	FHitResult GroundHit;
	const bool bGroundHit = World->LineTraceSingleByChannel(GroundHit, TraceStart, TraceEnd, ECC_Visibility, Params)
		|| World->LineTraceSingleByChannel(GroundHit, TraceStart, TraceEnd, ECC_WorldStatic, Params);
	if (!bGroundHit || GroundHit.ImpactNormal.Z < 0.55f)
	{
		return false;
	}

	const float GroundZ = GroundHit.ImpactPoint.Z;
	const float VehicleZ = Vehicle->GetActorLocation().Z;
	if (GroundZ < VehicleZ - 160.f || GroundZ > VehicleZ + 140.f)
	{
		return false;
	}

	const FVector CapsuleCenter(GroundHit.ImpactPoint.X, GroundHit.ImpactPoint.Y, GroundZ + CapsuleHalfHeight + 3.f);
	const FCollisionShape Capsule = FCollisionShape::MakeCapsule(CapsuleRadius, CapsuleHalfHeight);

	if (World->OverlapBlockingTestByChannel(CapsuleCenter, FQuat::Identity, ECC_Pawn, Capsule, Params)
		|| World->OverlapBlockingTestByChannel(CapsuleCenter, FQuat::Identity, ECC_WorldStatic, Capsule, Params))
	{
		return false;
	}

	const FVector SweepStart = Vehicle->GetActorLocation() + FVector(0.f, 0.f, 40.f);
	FHitResult SweepHit;
	if (World->SweepSingleByChannel(SweepHit, SweepStart, CapsuleCenter, FQuat::Identity, ECC_Pawn, Capsule, Params)
		&& SweepHit.bBlockingHit
		&& SweepHit.GetActor() != Vehicle)
	{
		return false;
	}

	OutLocation = CapsuleCenter;
	return true;
}

bool ASektorCPlayerController::FindSafeVehicleExitLocation(AWheeledVehiclePawn* Vehicle, ACharacter* Char, FVector& OutLocation) const
{
	if (!IsValid(Vehicle))
	{
		return false;
	}

	const FVector VehLoc = Vehicle->GetActorLocation();
	const FVector Forward = Vehicle->GetActorForwardVector();
	const FVector Right = Vehicle->GetActorRightVector();

	float SideOffset = 210.f;
	float LongOffset = 280.f;
	float RoofZ = 160.f;
	if (USkeletalMeshComponent* VehMesh = Vehicle->GetMesh())
	{
		const FVector Extent = VehMesh->GetLocalBounds().BoxExtent * VehMesh->GetComponentScale().GetAbs();
		SideOffset = FMath::Max(190.f, Extent.Y + 95.f);
		LongOffset = FMath::Max(250.f, Extent.X + 110.f);
		RoofZ = FMath::Max(120.f, Extent.Z + 40.f);
	}

	const FVector CandidateXY[5] = {
		VehLoc - Right * SideOffset,          // 1. Fahrerseite links
		VehLoc + Right * SideOffset,          // 2. Beifahrerseite rechts
		VehLoc - Forward * LongOffset,        // 3. hinten
		VehLoc + Forward * LongOffset,        // 4. vorne
		VehLoc + FVector(0.f, 0.f, RoofZ)     // 5. Dach-Fallback (XY trotzdem prufen)
	};

	for (int32 i = 0; i < 4; ++i)
	{
		if (IsExitCandidateSafe(Vehicle, Char, CandidateXY[i], VehLoc.Z, OutLocation))
		{
			return true;
		}
	}

	// Wider offsets if the first ring is blocked by railings / walls.
	const FVector WideXY[4] = {
		VehLoc - Right * (SideOffset + 70.f),
		VehLoc + Right * (SideOffset + 70.f),
		VehLoc - Forward * (LongOffset + 80.f),
		VehLoc + Forward * (LongOffset + 80.f)
	};
	for (int32 i = 0; i < 4; ++i)
	{
		if (IsExitCandidateSafe(Vehicle, Char, WideXY[i], VehLoc.Z, OutLocation))
		{
			return true;
		}
	}

	if (IsExitCandidateSafe(Vehicle, Char, VehLoc, VehLoc.Z + RoofZ, OutLocation))
	{
		return true;
	}

	float CapsuleHalfHeight = 88.f;
	if (Char)
	{
		if (UCapsuleComponent* Capsule = Char->GetCapsuleComponent())
		{
			CapsuleHalfHeight = Capsule->GetScaledCapsuleHalfHeight();
		}
	}
	OutLocation = VehLoc + FVector(0.f, 0.f, RoofZ + CapsuleHalfHeight);
	return true;
}

void ASektorCPlayerController::ExitVehicle(AWheeledVehiclePawn* Vehicle)
{
	UWorld* World = GetWorld();
	if (!World || !IsValid(Vehicle))
	{
		return;
	}

	ApplyVehicleParkedState(Vehicle, true);

	ACharacter* Char = SavedCharacter.Get();
	if (!Char)
	{
		Char = Cast<ACharacter>(UGameplayStatics::GetActorOfClass(World, ACharacter::StaticClass()));
	}
	if (!Char)
	{
		return;
	}

	FVector ExitLoc = Vehicle->GetActorLocation() + FVector(0.f, 0.f, 220.f);
	FindSafeVehicleExitLocation(Vehicle, Char, ExitLoc);

	Char->DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
	Char->SetActorHiddenInGame(false);
	Char->SetActorEnableCollision(true);
	Char->SetActorLocationAndRotation(
		ExitLoc,
		FRotator(0.f, Vehicle->GetActorRotation().Yaw, 0.f),
		false,
		nullptr,
		ETeleportType::TeleportPhysics);

	if (UCharacterMovementComponent* CMC = Char->GetCharacterMovement())
	{
		CMC->SetMovementMode(MOVE_Walking);
		CMC->MaxWalkSpeed = WalkSpeed;
	}

	BlendViewToPawn(Char);
	RefreshInteractFocus();
}
