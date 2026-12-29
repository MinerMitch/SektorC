#include "SektorCInteractableComponent.h"

#include "GameFramework/Actor.h"
#include "GameFramework/PlayerController.h"

USektorCInteractableComponent::USektorCInteractableComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
	PromptText = NSLOCTEXT("SektorC", "DefaultInteractPrompt", "Interagieren");
	InteractionRadius = 280.f;
	bCanInteract = true;
	Priority = 0;
}

FText USektorCInteractableComponent::GetInteractionPrompt_Implementation(const APlayerController* Interactor) const
{
	return PromptText;
}

bool USektorCInteractableComponent::CanInteract_Implementation(const APlayerController* Interactor) const
{
	return bCanInteract && GetOwner() && !GetOwner()->IsHidden();
}

void USektorCInteractableComponent::ExecuteInteract_Implementation(APlayerController* Interactor)
{
	if (!CanInteract_Implementation(Interactor))
	{
		return;
	}
	OnInteracted.Broadcast(Interactor);
}

FVector USektorCInteractableComponent::GetInteractionWorldLocation_Implementation() const
{
	if (const AActor* Owner = GetOwner())
	{
		return Owner->GetActorLocation();
	}
	return FVector::ZeroVector;
}
