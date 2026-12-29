#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "SektorCPlayerController.generated.h"

class UInputAction;
class UInputMappingContext;
class ACharacter;
class USektorCTraversalComponent;
class AWheeledVehiclePawn;
class AActor;
class SSektorCTeleportMenu;

/** Ein verifiziertes Teleportziel auf einer befahrbaren Strasse in L_Schlossberg. */
USTRUCT(BlueprintType)
struct FSektorCTeleportDestination
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Teleport")
	FString DisplayName;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Teleport")
	FString Subtitle;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Teleport")
	FVector Location = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Teleport")
	float Yaw = 0.f;
};

UCLASS()
class SEKTORC_API ASektorCPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	ASektorCPlayerController();

	/** GE130: Teleportiert das aktuelle bzw. naechstgelegene Spieler-Auto aufrecht neben den Spieler (auch per Konsole: "ResetPlayerVehicle"). */
	UFUNCTION(BlueprintCallable, Exec, Category = "Vehicle")
	void ResetPlayerVehicle();

	USektorCTraversalComponent* GetTraversalComponent() const { return ActiveTraversal.Get(); }

	UFUNCTION(BlueprintPure, Category = "SektorC|Interact")
	bool HasActiveInteractPrompt() const { return bHasActiveInteractPrompt; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Interact")
	FText GetActiveInteractPromptText() const { return ActiveInteractPrompt; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Interact")
	FVector GetActiveInteractWorldLocation() const { return ActiveInteractWorldLocation; }

	UFUNCTION(BlueprintPure, Category = "Vehicle")
	bool IsDrivingVehicle() const;

	UFUNCTION(BlueprintCallable, Exec, Category = "Teleport")
	void ToggleTeleportMenu();

	UFUNCTION(BlueprintCallable, Exec, Category = "Teleport")
	void OpenTeleportMenu();

	UFUNCTION(BlueprintCallable, Exec, Category = "Teleport")
	void CloseTeleportMenu();

	UFUNCTION(BlueprintCallable, Exec, Category = "Teleport")
	void TeleportToIndex(int32 DestinationIndex);

	UFUNCTION(BlueprintPure, Category = "Teleport")
	bool IsTeleportMenuOpen() const { return bTeleportMenuOpen; }

	const TArray<FSektorCTeleportDestination>& GetTeleportDestinations() const { return TeleportDestinations; }

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void SetupInputComponent() override;
	virtual void OnPossess(APawn* InPawn) override;
	virtual void PlayerTick(float DeltaTime) override;

	void ApplyMappingContextsForPawn(APawn* InPawn);
	void EnsureTraversalOnCharacter(APawn* InPawn);
	void ApplyGTA5VehiclePhysics(AWheeledVehiclePawn* Vehicle);

	void HandleInteract();
	void HandleSprintStart();
	void HandleSprintStop();
	void HandleGrab();
	void HandleSpace();
	void HandleReleaseOrDive();

	// Shadow Protocol & Informant Stealth handlers
	void HandleShadowProtocolToggle();
	void HandleShadowProtocolHack();
	void HandleDeployFalseTrail();
	void HandleDirectionalMicStart();
	void HandleDirectionalMicStop();

	// GE130: Auto-Reset (Taste F5) - setzt das Spieler-Auto aufrecht neben dem Spieler ab
	void HandleResetPlayerVehicle();

	void HandleTeleportMenuToggle();
	void HandleTeleportMenuEscape();
	void EnsureTeleportDestinations();
	float TraceTeleportGroundZ(const FVector& Target, const TArray<AActor*>& IgnoreActors) const;
	void ZeroVehiclePhysics(AWheeledVehiclePawn* Vehicle) const;
	AWheeledVehiclePawn* FindPlayerVehicleForTeleport() const;
	void TeleportVehicleTo(AWheeledVehiclePawn* Vehicle, const FVector& Location, float Yaw);
	void ApplyTeleportInputMode(bool bMenuOpen);

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputAction> InteractAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputAction> SprintAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> DefaultMappingContext;

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> MouseLookMappingContext;

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> VehicleMappingContext;

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> VehicleMouseLookMappingContext;

	UPROPERTY(EditDefaultsOnly, Category = "Movement")
	float WalkSpeed = 500.f;

	UPROPERTY(EditDefaultsOnly, Category = "Movement")
	float SprintSpeed = 850.f;

	UPROPERTY(EditDefaultsOnly, Category = "Vehicle")
	float VehicleEnterRadius = 500.f;

	UPROPERTY(EditDefaultsOnly, Category = "Vehicle")
	float VehicleCameraBlendTime = 0.40f;

private:
	void RefreshInteractFocus();
	void ClearInteractFocus();
	void EnterVehicle(AWheeledVehiclePawn* Vehicle, ACharacter* Char);
	void ExitVehicle(AWheeledVehiclePawn* Vehicle);
	bool FindSafeVehicleExitLocation(AWheeledVehiclePawn* Vehicle, ACharacter* Char, FVector& OutLocation) const;
	bool IsExitCandidateSafe(AWheeledVehiclePawn* Vehicle, ACharacter* Char, const FVector& CandidateXY, float ProbeZ, FVector& OutLocation) const;
	void BlendViewToPawn(APawn* NewPawn);
	void ApplyVehicleParkedState(AWheeledVehiclePawn* Vehicle, bool bParked);
	FText BuildVehicleEnterPrompt(const AWheeledVehiclePawn* Vehicle) const;
	static FText PrefixInteractKey(const FText& Prompt);

	TWeakObjectPtr<ACharacter> SavedCharacter;
	TWeakObjectPtr<AWheeledVehiclePawn> LastVehicle;
	TWeakObjectPtr<USektorCTraversalComponent> ActiveTraversal;
	TWeakObjectPtr<AActor> ActiveInteractActor;
	TWeakObjectPtr<AWheeledVehiclePawn> ActiveInteractVehicle;
	FText ActiveInteractPrompt;
	FVector ActiveInteractWorldLocation = FVector::ZeroVector;
	double LastInteractTime = -10.0;
	float InteractFocusTimer = 0.f;
	bool bMicKeyHeld = false;
	bool bHasActiveInteractPrompt = false;
	bool bActiveInteractIsVehicle = false;

	TArray<FSektorCTeleportDestination> TeleportDestinations;
	TSharedPtr<SSektorCTeleportMenu> TeleportMenuWidget;
	bool bTeleportMenuOpen = false;
	bool bTeleportWidgetAdded = false;
};
