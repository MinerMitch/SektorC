#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCTrafficManager.generated.h"

class ASektorCTrafficLane;
class ASektorCTrafficVehicle;

UCLASS(Blueprintable)
class SEKTORC_API ASektorCTrafficManager : public AActor
{
	GENERATED_BODY()

public:
	ASektorCTrafficManager();

	// GE142: Schalter fuer den NPC-Fahrzeugverkehr. false = platzierte NPC-Verkehrsautos werden bei BeginPlay entfernt (reversibel: wieder auf true setzen).
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traffic")
	bool bEnableTraffic = true;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	float NearLODDistanceCm = 15000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	float MidLODDistanceCm = 40000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	float RecycleDistanceCm = 60000.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "AAA Traffic")
	bool bEnableBubbleRecycling = true;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Traffic")
	TArray<TObjectPtr<ASektorCTrafficLane>> ManagedLanes;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "AAA Traffic")
	TArray<TObjectPtr<ASektorCTrafficVehicle>> ManagedVehicles;

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

private:
	FVector GetViewerLocation() const;
	TArray<AActor*> VehicleIgnoreList;
	float MidAccum = 0.0f;
	float FarAccum = 0.0f;
};
