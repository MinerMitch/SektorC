#include "SektorCMissionObjectiveActor.h"

#include "Components/PointLightComponent.h"
#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "SektorCInteractableComponent.h"
#include "SektorCMissionSubsystem.h"
#include "UObject/ConstructorHelpers.h"

ASektorCMissionObjectiveActor::ASektorCMissionObjectiveActor()
{
	PrimaryActorTick.bCanEverTick = true;

	RootComp = CreateDefaultSubobject<USceneComponent>(TEXT("RootComp"));
	SetRootComponent(RootComp);

	static ConstructorHelpers::FObjectFinder<UStaticMesh> CylinderMesh(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> EmissiveMat(TEXT("/Engine/EngineMaterials/EmissiveMeshMaterial.EmissiveMeshMaterial"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> BasicMat(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));

	MarkerMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("MarkerMesh"));
	MarkerMesh->SetupAttachment(RootComp);
	if (CylinderMesh.Succeeded())
	{
		MarkerMesh->SetStaticMesh(CylinderMesh.Object);
	}
	if (EmissiveMat.Succeeded())
	{
		MarkerMesh->SetMaterial(0, EmissiveMat.Object);
	}
	else if (BasicMat.Succeeded())
	{
		MarkerMesh->SetMaterial(0, BasicMat.Object);
	}
	MarkerMesh->SetRelativeLocation(FVector(0.f, 0.f, 42.f));
	MarkerMesh->SetRelativeScale3D(FVector(0.12f, 0.12f, 0.84f));
	MarkerMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	MarkerMesh->SetCastShadow(false);
	MarkerMesh->SetReceivesDecals(false);

	MarkerLight = CreateDefaultSubobject<UPointLightComponent>(TEXT("MarkerLight"));
	MarkerLight->SetupAttachment(RootComp);
	MarkerLight->SetRelativeLocation(FVector(0.f, 0.f, 78.f));
	MarkerLight->SetIntensity(650.f);
	MarkerLight->SetAttenuationRadius(280.f);
	MarkerLight->SetLightColor(FLinearColor(0.96f, 0.72f, 0.22f));
	MarkerLight->SetCastShadows(false);
	MarkerLight->bUseInverseSquaredFalloff = true;

	InteractableComponent = CreateDefaultSubobject<USektorCInteractableComponent>(TEXT("InteractableComponent"));
	InteractableComponent->PromptText = NSLOCTEXT("SektorC", "RadioInteractPrompt", "Funkpunkt sichern");
	InteractableComponent->InteractionRadius = 280.f;
	InteractableComponent->bCanInteract = true;
	InteractableComponent->Priority = 10;

	ObjectiveId = FName(TEXT("Schlossberg_Funkpunkt"));
	bRequireInteract = true;
	TriggerRadius = 280.f;
}

void ASektorCMissionObjectiveActor::BeginPlay()
{
	Super::BeginPlay();
	ApplyMarkerMaterials();

	if (InteractableComponent)
	{
		InteractableComponent->OnInteracted.AddDynamic(this, &ASektorCMissionObjectiveActor::HandleInteracted);
		InteractableComponent->bCanInteract = bRequireInteract;
		InteractableComponent->InteractionRadius = TriggerRadius;
	}
}

void ASektorCMissionObjectiveActor::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	if (bCompletedVisuals || bRequireInteract)
	{
		return;
	}

	if (IsLocalPlayerInRange())
	{
		NotifyMissionInteract(UGameplayStatics::GetPlayerController(this, 0));
	}
}

void ASektorCMissionObjectiveActor::ConfigureForObjective(FName InObjectiveId, const FText& InPrompt, bool bInRequireInteract, float InTriggerRadius)
{
	ObjectiveId = InObjectiveId;
	bRequireInteract = bInRequireInteract;
	TriggerRadius = FMath::Max(80.f, InTriggerRadius);

	if (InteractableComponent)
	{
		InteractableComponent->PromptText = InPrompt;
		InteractableComponent->bCanInteract = bRequireInteract && !bCompletedVisuals;
		InteractableComponent->InteractionRadius = TriggerRadius;
	}
}

void ASektorCMissionObjectiveActor::SetObjectiveCompletedVisuals()
{
	bCompletedVisuals = true;
	if (InteractableComponent)
	{
		InteractableComponent->bCanInteract = false;
	}
	if (MarkerLight)
	{
		MarkerLight->SetLightColor(FLinearColor(0.28f, 0.86f, 0.42f));
		MarkerLight->SetIntensity(280.f);
	}
	if (MarkerMID)
	{
		const FLinearColor DoneCol(0.28f, 0.86f, 0.42f, 1.f);
		MarkerMID->SetVectorParameterValue(TEXT("Color"), DoneCol);
		MarkerMID->SetVectorParameterValue(TEXT("EmissiveColor"), DoneCol);
	}
}

FText ASektorCMissionObjectiveActor::GetInteractionPrompt_Implementation(const APlayerController* Interactor) const
{
	if (InteractableComponent)
	{
		return InteractableComponent->GetInteractionPrompt_Implementation(Interactor);
	}
	return NSLOCTEXT("SektorC", "RadioInteractPrompt", "Funkpunkt sichern");
}

bool ASektorCMissionObjectiveActor::CanInteract_Implementation(const APlayerController* Interactor) const
{
	if (bCompletedVisuals || !bRequireInteract)
	{
		return false;
	}
	if (UWorld* World = GetWorld())
	{
		if (USektorCMissionSubsystem* Mission = World->GetSubsystem<USektorCMissionSubsystem>())
		{
			const FSektorCMissionObjective Current = Mission->GetCurrentObjective();
			if (Mission->HasActiveMission() && Current.Id != ObjectiveId)
			{
				return false;
			}
		}
	}
	if (InteractableComponent)
	{
		return InteractableComponent->CanInteract_Implementation(Interactor);
	}
	return true;
}

void ASektorCMissionObjectiveActor::ExecuteInteract_Implementation(APlayerController* Interactor)
{
	if (!CanInteract_Implementation(Interactor))
	{
		return;
	}
	if (InteractableComponent)
	{
		InteractableComponent->ExecuteInteract_Implementation(Interactor);
		return;
	}
	NotifyMissionInteract(Interactor);
}

FVector ASektorCMissionObjectiveActor::GetInteractionWorldLocation_Implementation() const
{
	return GetActorLocation() + FVector(0.f, 0.f, 70.f);
}

void ASektorCMissionObjectiveActor::HandleInteracted(APlayerController* Interactor)
{
	NotifyMissionInteract(Interactor);
}

void ASektorCMissionObjectiveActor::ApplyMarkerMaterials()
{
	if (!MarkerMesh)
	{
		return;
	}

	MarkerMID = MarkerMesh->CreateAndSetMaterialInstanceDynamic(0);
	if (!MarkerMID)
	{
		return;
	}

	const FLinearColor BeaconCol(0.98f, 0.74f, 0.22f, 1.f);
	MarkerMID->SetVectorParameterValue(TEXT("Color"), BeaconCol);
	MarkerMID->SetVectorParameterValue(TEXT("EmissiveColor"), BeaconCol);
	MarkerMID->SetScalarParameterValue(TEXT("EmissiveStrength"), 6.f);
	MarkerMID->SetScalarParameterValue(TEXT("Intensity"), 6.f);
}

void ASektorCMissionObjectiveActor::NotifyMissionInteract(APlayerController* Interactor)
{
	if (bCompletedVisuals)
	{
		return;
	}

	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}

	if (USektorCMissionSubsystem* Mission = World->GetSubsystem<USektorCMissionSubsystem>())
	{
		Mission->NotifyObjectiveInteracted(ObjectiveId);
	}
}

bool ASektorCMissionObjectiveActor::IsLocalPlayerInRange() const
{
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (!Pawn)
	{
		return false;
	}
	return FVector::DistSquared(Pawn->GetActorLocation(), GetActorLocation()) <= FMath::Square(TriggerRadius);
}
