#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "SektorCInteractable.h"
#include "SektorCInteractableComponent.generated.h"

class APlayerController;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FSektorCOnInteracted, APlayerController*, Interactor);

/**
 * Reusable interaction volume for doors, switches, radio points, mission objectives, etc.
 * Attach to any actor; ASektorCPlayerController discovers it by radius and view score.
 */
UCLASS(ClassGroup = (SektorC), meta = (BlueprintSpawnableComponent))
class SEKTORC_API USektorCInteractableComponent : public UActorComponent, public ISektorCInteractable
{
	GENERATED_BODY()

public:
	USektorCInteractableComponent();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Interact")
	FText PromptText;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Interact", meta = (ClampMin = "50.0", ClampMax = "2000.0"))
	float InteractionRadius = 280.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Interact")
	bool bCanInteract = true;

	/** Higher values win against nearer, lower-priority targets. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Interact")
	int32 Priority = 0;

	UPROPERTY(BlueprintAssignable, Category = "SektorC|Interact")
	FSektorCOnInteracted OnInteracted;

	virtual FText GetInteractionPrompt_Implementation(const APlayerController* Interactor) const override;
	virtual bool CanInteract_Implementation(const APlayerController* Interactor) const override;
	virtual void ExecuteInteract_Implementation(APlayerController* Interactor) override;
	virtual FVector GetInteractionWorldLocation_Implementation() const override;
};
