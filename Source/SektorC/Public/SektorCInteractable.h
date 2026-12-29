#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "SektorCInteractable.generated.h"

class APlayerController;

UINTERFACE(BlueprintType)
class SEKTORC_API USektorCInteractable : public UInterface
{
	GENERATED_BODY()
};

/**
 * Generic world interaction contract for doors, switches, radio points, mission goals, etc.
 * C++ callers should use ISektorCInteractable::Execute_* so Blueprint implementers work too.
 */
class SEKTORC_API ISektorCInteractable
{
	GENERATED_BODY()

public:
	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "SektorC|Interact")
	FText GetInteractionPrompt(const APlayerController* Interactor) const;

	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "SektorC|Interact")
	bool CanInteract(const APlayerController* Interactor) const;

	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "SektorC|Interact")
	void ExecuteInteract(APlayerController* Interactor);

	UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category = "SektorC|Interact")
	FVector GetInteractionWorldLocation() const;
};
