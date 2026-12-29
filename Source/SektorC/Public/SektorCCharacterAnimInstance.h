#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "SektorCCharacterAnimInstance.generated.h"

class ACharacter;
class UCharacterMovementComponent;
class USkeletalMeshComponent;

/**
 * AnimInstance-Basis fuer die m_002-Spielfigur.
 *
 * Liest CharacterMovement pro Frame und berechnet Foot-IK-Ziele fuer die
 * echten Crowd-/MetaHuman-Bone-Namen (pelvis, thigh_*, calf_*, foot_*, ball_*).
 * Die Werte sind BlueprintReadOnly, damit ein AnimBP sie per Two-Bone-IK und
 * ModifyBone anwenden kann.
 *
 * Sicherheit:
 * - Null-Checks auf Pawn, Mesh und Movement.
 * - Foot-IK nur im echten Stillstand (Idle). Beim Gehen, Joggen, Sprinten
 *   und Fallen blendet FootIKAlpha schnell auf 0.
 * - Die Idle-IK misst gegen den Kapselboden, nicht gegen den bereits
 *   animierten oder im Vorframe verschobenen Fuss-Bone.
 * - Fehlende Bones oder fehlgeschlagene Traces lassen das IK aus, statt zu crashen.
 */
UCLASS(Blueprintable, BlueprintType)
class SEKTORC_API USektorCCharacterAnimInstance : public UAnimInstance
{
	GENERATED_BODY()

public:
	USektorCCharacterAnimInstance();

	virtual void NativeInitializeAnimation() override;
	virtual void NativeUpdateAnimation(float DeltaSeconds) override;

	/** Horizontale Geschwindigkeit in cm/s. */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|Locomotion")
	float GroundSpeed = 0.f;

	/** Bewegungsrichtung relativ zur Actor-Rotation, -180..180. */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|Locomotion")
	float Direction = 0.f;

	/** True, wenn die Boden-Geschwindigkeit ueber der Schwelle liegt. */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|Locomotion")
	bool bShouldMove = false;

	/** Gespiegelt von CharacterMovement::IsFalling(). */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|Locomotion")
	bool bIsFalling = false;

	/**
	 * PlayRate fuer den Locomotion-BlendSpace.
	 * Die Samples tragen bereits ihre eigene RateScale; dieser Wert bleibt 1,
	 * damit keine Doppel-Skalierung entsteht.
	 */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|Locomotion")
	float LocomotionPlayRate = 1.f;

	/** 0 = IK aus (Bewegung/Fallen/ungueltig), 1 = volles Foot-IK nur im Idle. */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|FootIK")
	float FootIKAlpha = 0.f;

	/** Pelvis-Versatz in Component-Space, Z nach oben. */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|FootIK")
	FVector PelvisOffset = FVector::ZeroVector;

	/** Welt-Ziel fuer Two-Bone-IK des linken Fusses (foot_l). */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|FootIK")
	FVector LeftFootEffector = FVector::ZeroVector;

	/** Welt-Ziel fuer Two-Bone-IK des rechten Fusses (foot_r). */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|FootIK")
	FVector RightFootEffector = FVector::ZeroVector;

	/** Knie-Ziel links, Welt, typischerweise vor calf_l. */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|FootIK")
	FVector LeftJointTarget = FVector::ZeroVector;

	/** Knie-Ziel rechts, Welt, typischerweise vor calf_r. */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|FootIK")
	FVector RightJointTarget = FVector::ZeroVector;

	/** Zusaetzliche Fussrotation links. Bleibt Zero, damit der Knoechel nicht verdreht. */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|FootIK")
	FRotator LeftFootRotation = FRotator::ZeroRotator;

	/** Zusaetzliche Fussrotation rechts. Bleibt Zero, damit der Knoechel nicht verdreht. */
	UPROPERTY(BlueprintReadOnly, Category = "SektorC|FootIK")
	FRotator RightFootRotation = FRotator::ZeroRotator;

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	FName PelvisBone = TEXT("pelvis");

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	FName LeftThighBone = TEXT("thigh_l");

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	FName LeftCalfBone = TEXT("calf_l");

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	FName LeftFootBone = TEXT("foot_l");

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	FName LeftBallBone = TEXT("ball_l");

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	FName RightThighBone = TEXT("thigh_r");

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	FName RightCalfBone = TEXT("calf_r");

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	FName RightFootBone = TEXT("foot_r");

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	FName RightBallBone = TEXT("ball_r");

	/** Trace startet so viele cm ueber dem Kapselboden. */
	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	float TraceUpCm = 50.f;

	/** Trace endet so viele cm unter dem Kapselboden. */
	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	float TraceDownCm = 70.f;

	/** Abstand vom Foot-Bone zur Sohle. Idle-Pose von m_002 liegt nahe 0. */
	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	float FootBoneHeightCm = 1.5f;

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	float MaxPelvisDropCm = 16.f;

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	float MaxPelvisRaiseCm = 6.f;

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	float MaxFootAdjustCm = 18.f;

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	float MaxFootRaiseCm = 10.f;

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	float MaxFootPitchDeg = 35.f;

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	float MaxFootRollDeg = 25.f;

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	float IKInterpSpeed = 12.f;

	UPROPERTY(EditDefaultsOnly, Category = "SektorC|FootIK")
	float IKAlphaInterpSpeed = 12.f;

	/** Foot-IK nur im Idle. Bei false bleibt FootIKAlpha 0. */
	UPROPERTY(EditDefaultsOnly, BlueprintReadWrite, Category = "SektorC|FootIK")
	bool bEnableFootIK = true;

	/** Walk-Sample-Geschwindigkeit des BlendSpace, nur fuer optionale PlayRate-Korrektur. */
	UPROPERTY(EditDefaultsOnly, Category = "SektorC|Locomotion")
	float BlendSpaceMaxSpeed = 850.f;

protected:
	void ResetIKTargets();
	void UpdateLocomotion(float DeltaSeconds);
	void UpdateFootIK(float DeltaSeconds);

	float GetCapsuleBottomZ(const USkeletalMeshComponent* Mesh) const;
	bool TraceFoot(const USkeletalMeshComponent* Mesh, FName FootBone, float CapsuleBottomZ, FHitResult& OutHit) const;
	FRotator MakeFootRotation(const FVector& GroundNormal, const FTransform& MeshTransform) const;

	UPROPERTY(Transient)
	TObjectPtr<ACharacter> CachedCharacter;

	UPROPERTY(Transient)
	TObjectPtr<UCharacterMovementComponent> CachedMovement;

	float LeftFootOffsetZ = 0.f;
	float RightFootOffsetZ = 0.f;
	float CurrentPelvisOffsetZ = 0.f;
	FRotator CurrentLeftFootRotation = FRotator::ZeroRotator;
	FRotator CurrentRightFootRotation = FRotator::ZeroRotator;
};
