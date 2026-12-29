#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCSurveillanceCamera.generated.h"

class UStaticMeshComponent;
class USceneComponent;
class UMaterialInstanceDynamic;

UENUM(BlueprintType)
enum class ESektorCCameraState : uint8
{
	Normal   UMETA(DisplayName = "Normal"),
	Alert    UMETA(DisplayName = "Verdacht"),
	Alarm    UMETA(DisplayName = "Alarm"),
	Hacked   UMETA(DisplayName = "Schattenprotokoll (Gehackt)")
};

UCLASS(Blueprintable)
class SEKTORC_API ASektorCSurveillanceCamera : public AActor
{
	GENERATED_BODY()

public:
	ASektorCSurveillanceCamera();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaTime) override;

	UFUNCTION(BlueprintCallable, Category = "SektorC|Camera")
	void HackCamera(float DurationSeconds = 22.0f);

	UFUNCTION(BlueprintPure, Category = "SektorC|Camera")
	bool IsHacked() const { return CameraState == ESektorCCameraState::Hacked; }

	UFUNCTION(BlueprintPure, Category = "SektorC|Camera")
	ESektorCCameraState GetCameraState() const { return CameraState; }

	// Designer-tunable camera properties
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Camera")
	FString CameraZoneName = TEXT("Schloßberg-Kamera");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Camera")
	float SweepHalfAngleDeg = 48.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Camera")
	float SweepSpeedDegPerSec = 20.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Camera")
	float PitchDownDeg = -24.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Camera")
	float DetectionRange = 2600.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Camera")
	float DetectionHalfAngleDeg = 30.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Camera")
	float SuspicionRatePerSecond = 11.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|Camera")
	float ConePreviewDistance = 3800.0f;

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USceneComponent> RootComp;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> MountArmMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<USceneComponent> CameraHeadPivot;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> HousingMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> LensMesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
	TObjectPtr<UStaticMeshComponent> StatusLedMesh;

private:
	void UpdateLedColor();
	void DrawVisionCone(const FVector& Origin, const FVector& ForwardDir) const;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> LedMaterialDyn;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> HousingMaterialDyn;

	ESektorCCameraState CameraState = ESektorCCameraState::Normal;
	float SweepTime = 0.f;
	float LocalAlert = 0.f;
	float HackTimeRemaining = 0.f;
	float AlarmReportAccumulator = 0.f;
};
