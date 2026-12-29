#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCInteractable.h"
#include "SektorCMissionObjectiveActor.generated.h"

class UPointLightComponent;
class UStaticMeshComponent;
class USektorCInteractableComponent;
class UMaterialInstanceDynamic;
class APlayerController;

/**
 * Placeable mission marker with a subtle emissive beacon.
 * Completes via [E] interact and/or proximity, depending on bRequireInteract.
 */
UCLASS(Blueprintable)
class SEKTORC_API ASektorCMissionObjectiveActor : public AActor, public ISektorCInteractable
{
	GENERATED_BODY()

public:
	ASektorCMissionObjectiveActor();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Mission")
	TObjectPtr<USceneComponent> RootComp;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Mission")
	TObjectPtr<UStaticMeshComponent> MarkerMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Mission")
	TObjectPtr<UPointLightComponent> MarkerLight;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "SektorC|Mission")
	TObjectPtr<USektorCInteractableComponent> InteractableComponent;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	FName ObjectiveId;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	bool bRequireInteract = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Mission")
	float TriggerRadius = 280.f;

	UFUNCTION(BlueprintCallable, Category = "SektorC|Mission")
	void ConfigureForObjective(FName InObjectiveId, const FText& InPrompt, bool bInRequireInteract, float InTriggerRadius);

	UFUNCTION(BlueprintCallable, Category = "SektorC|Mission")
	void SetObjectiveCompletedVisuals();

	virtual FText GetInteractionPrompt_Implementation(const APlayerController* Interactor) const override;
	virtual bool CanInteract_Implementation(const APlayerController* Interactor) const override;
	virtual void ExecuteInteract_Implementation(APlayerController* Interactor) override;
	virtual FVector GetInteractionWorldLocation_Implementation() const override;

protected:
	UFUNCTION()
	void HandleInteracted(APlayerController* Interactor);

	void ApplyMarkerMaterials();
	void NotifyMissionInteract(APlayerController* Interactor);
	bool IsLocalPlayerInRange() const;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> MarkerMID;

	bool bCompletedVisuals = false;
};
