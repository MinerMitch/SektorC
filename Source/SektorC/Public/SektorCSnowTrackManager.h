#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SektorCSnowTrackManager.generated.h"

class UTextureRenderTarget2D;
class UMaterialParameterCollection;
class AWheeledVehiclePawn;
class ASektorCInformantNPC;

/**
 * Real-time toroidal snow track manager for Sektor C (L_Schlossberg).
 * Stamps player footprints, 4-wheel vehicle tire ruts, and nearby NPC footprints
 * into a 1024x1024 RGBA8 rolling world-space RenderTarget (/Game/SektorC/Materials/RT_SnowTracks)
 * and updates /Game/SektorC/Materials/MPC_SnowTracks (TrackOrigin).
 *
 * Channels of RT_SnowTracks (FColor -> PF_B8G8R8A8):
 *   R = TrackDepth (0..1)
 *   G = Displaced snow rim around track (0..1)
 *   B = TireFactor (0 = boot footprint, 1 = heavy vehicle tire rut)
 *   A = 255
 */
UCLASS(Blueprintable)
class SEKTORC_API ASektorCSnowTrackManager : public AActor
{
	GENERATED_BODY()

public:
	ASektorCSnowTrackManager();

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaTime) override;

	/** RenderTarget asset sampled by M_Strassen_v6_PBR and M_Landscape_SektorC. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|SnowTracks")
	TObjectPtr<UTextureRenderTarget2D> TrackRenderTarget = nullptr;

	/** MaterialParameterCollection holding TrackOrigin (XY = center, Z = world size cm, W = snow depth cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|SnowTracks")
	TObjectPtr<UMaterialParameterCollection> SnowTracksMPC = nullptr;

	/** World size in cm covered by the 1024x1024 toroidal texture (4000 cm = 40 m -> 3.9 cm/texel). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|SnowTracks", meta = (ClampMin = "1000.0", ClampMax = "10000.0"))
	float TrackWorldSizeCm = 4000.0f;

	/** Apparent snow depth in cm passed to the shader (MPC TrackOrigin.W). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|SnowTracks", meta = (ClampMin = "1.0", ClampMax = "15.0"))
	float SnowDepthCm = 6.0f;

	/** Step distance in cm between alternating left/right player footprints. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|SnowTracks")
	float PlayerStepLengthCm = 58.0f;

	/** Lateral offset in cm from character center to left/right boot. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|SnowTracks")
	float FootLateralOffsetCm = 13.0f;

	/** Tire rut width in cm for vehicle wheels. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|SnowTracks")
	float TireWidthCm = 26.0f;

	/** Seconds for a full-depth track to completely snow back over (0 = disabled). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|SnowTracks", meta = (ClampMin = "0.0"))
	float SnowfallFillTimeSec = 105.0f;

	/** Radius in cm around the player within which Informant NPCs also leave footprints. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "SektorC|SnowTracks")
	float NpcTrackRadiusCm = 1800.0f;

	/** Clears all tracks back to fresh untouched snow. */
	UFUNCTION(BlueprintCallable, CallInEditor, Category = "SektorC|SnowTracks")
	void ClearAllTracks();

	/** Stamps a single oriented boot footprint at WorldPos. */
	UFUNCTION(BlueprintCallable, Category = "SektorC|SnowTracks")
	void StampFootprint(const FVector& WorldPos, const FVector2D& ForwardDir, float LengthCm = 30.0f, float WidthCm = 14.0f, float Depth = 0.90f);

	/** Stamps a continuous tire rut segment from StartPos to EndPos. */
	UFUNCTION(BlueprintCallable, Category = "SektorC|SnowTracks")
	void StampTireSegment(const FVector& StartPos, const FVector& EndPos, float WidthCm = 26.0f, float Depth = 1.0f);

	/** Diagnostic helper callable from Editor/Python to verify GPU upload works cleanly. */
	UFUNCTION(BlueprintCallable, CallInEditor, Category = "SektorC|SnowTracks")
	void StampTestPatternAt(const FVector& WorldCenter);

private:
	static constexpr int32 TexSize = 1024;

	struct FVehicleTrackState
	{
		TWeakObjectPtr<AWheeledVehiclePawn> Vehicle;
		FVector PrevWheelPos[4] = { FVector::ZeroVector, FVector::ZeroVector, FVector::ZeroVector, FVector::ZeroVector };
		bool bHasPrevPos[4] = { false, false, false, false };
		float WheelTravelDist[4] = { 0.0f, 0.0f, 0.0f, 0.0f };
	};

	struct FNpcTrackState
	{
		TWeakObjectPtr<ASektorCInformantNPC> Npc;
		FVector LastStepPos = FVector::ZeroVector;
		bool bInitialized = false;
		bool bNextFootRight = false;
	};

	TArray<FColor> CpuBuffer;
	bool bBufferInitialized = false;
	bool bDirty = false;
	bool bFullUploadPending = false;

	// Rolling toroidal center in unbounded world texel coordinates
	bool bHasCenter = false;
	int32 CenterTexelX = 0;
	int32 CenterTexelY = 0;

	// Player footstep state
	FVector PlayerLastStepPos = FVector::ZeroVector;
	bool bPlayerStepInitialized = false;
	bool bPlayerNextFootRight = false;
	bool bPlayerWasInAir = false;

	// Cached actors
	TArray<FVehicleTrackState> TrackedVehicles;
	TArray<FNpcTrackState> TrackedNpcs;
	float ActorRefreshTimer = 0.0f;

	// Snowfall decay accumulator
	float DecayAccumulator = 0.0f;
	float UploadThrottleTimer = 0.0f;

	void EnsureAssetsLoaded();
	void UpdateRollingWindow(const FVector& CenterWorldPos);
	void ClearColumn(int32 BufX);
	void ClearRow(int32 BufY);
	void UpdateMPC(const FVector& CenterWorldPos);
	void UploadBufferToGPU();
	void RefreshTrackedActors();
	void UpdatePlayerFootprints(APawn* PlayerPawn);
	void UpdateVehicleTracks(const FVector& CenterWorldPos);
	void UpdateNpcFootprints(const FVector& CenterWorldPos);
	void ApplySnowfallDecay(float DeltaTime);
	bool IsPositionNearGround(const FVector& Pos, float MaxDistCm) const;

	FORCEINLINE int32 WorldToTexel(float WorldCoord) const
	{
		const float TexelSizeCm = TrackWorldSizeCm / static_cast<float>(TexSize);
		return FMath::FloorToInt(WorldCoord / TexelSizeCm);
	}

	FORCEINLINE int32 WrapTexel(int32 Texel) const
	{
		const int32 Mod = Texel % TexSize;
		return Mod < 0 ? Mod + TexSize : Mod;
	}

	FORCEINLINE void WritePixelMax(int32 BufX, int32 BufY, uint8 Depth, uint8 Rim, uint8 TireFactor)
	{
		FColor& Px = CpuBuffer[BufY * TexSize + BufX];
		bool bChanged = false;
		if (Depth > Px.R) { Px.R = Depth; bChanged = true; }
		if (Rim > Px.G) { Px.G = Rim; bChanged = true; }
		if (TireFactor > Px.B) { Px.B = TireFactor; bChanged = true; }
		Px.A = 255;
		if (bChanged)
		{
			bDirty = true;
		}
	}
};
