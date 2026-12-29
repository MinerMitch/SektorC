#include "SektorCSnowTrackManager.h"
#include "../SektorCInformantNPC.h"

#include "Engine/TextureRenderTarget2D.h"
#include "TextureResource.h"
#include "RenderingThread.h"
#include "RHI.h"
#include "RHICommandList.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "WheeledVehiclePawn.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "EngineUtils.h"
#include "Engine/World.h"

ASektorCSnowTrackManager::ASektorCSnowTrackManager()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
}

void ASektorCSnowTrackManager::EnsureAssetsLoaded()
{
	if (!TrackRenderTarget)
	{
		TrackRenderTarget = LoadObject<UTextureRenderTarget2D>(
			nullptr, TEXT("/Game/SektorC/Materials/RT_SnowTracks.RT_SnowTracks"));
	}
	if (!SnowTracksMPC)
	{
		SnowTracksMPC = LoadObject<UMaterialParameterCollection>(
			nullptr, TEXT("/Game/SektorC/Materials/MPC_SnowTracks.MPC_SnowTracks"));
	}
	if (!bBufferInitialized)
	{
		CpuBuffer.SetNumZeroed(TexSize * TexSize);
		for (FColor& Px : CpuBuffer)
		{
			Px = FColor(0, 0, 0, 255);
		}
		bBufferInitialized = true;
	}
}

void ASektorCSnowTrackManager::BeginPlay()
{
	Super::BeginPlay();
	EnsureAssetsLoaded();
	ClearAllTracks();
	RefreshTrackedActors();

	if (APawn* PlayerPawn = UGameplayStatics::GetPlayerPawn(GetWorld(), 0))
	{
		const FVector StartPos = PlayerPawn->GetActorLocation();
		UpdateRollingWindow(StartPos);
		UpdateMPC(StartPos);
	}
}

void ASektorCSnowTrackManager::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	// Leave fresh snow in the editor viewport after stopping PIE
	ClearAllTracks();
	Super::EndPlay(EndPlayReason);
}

void ASektorCSnowTrackManager::ClearAllTracks()
{
	EnsureAssetsLoaded();
	for (FColor& Px : CpuBuffer)
	{
		Px = FColor(0, 0, 0, 255);
	}
	bHasCenter = false;
	bPlayerStepInitialized = false;
	bDirty = true;
	bFullUploadPending = true;
	UploadBufferToGPU();
}

void ASektorCSnowTrackManager::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	UWorld* World = GetWorld();
	if (!World) return;

	EnsureAssetsLoaded();
	if (!TrackRenderTarget) return;

	APawn* PlayerPawn = UGameplayStatics::GetPlayerPawn(World, 0);
	FVector CenterPos = GetActorLocation();
	if (PlayerPawn)
	{
		CenterPos = PlayerPawn->GetActorLocation();
	}

	// 1. Update rolling toroidal window & MPC
	UpdateRollingWindow(CenterPos);
	UpdateMPC(CenterPos);

	// 2. Periodically refresh vehicle/NPC lists
	ActorRefreshTimer += DeltaTime;
	if (ActorRefreshTimer >= 2.0f)
	{
		ActorRefreshTimer = 0.0f;
		RefreshTrackedActors();
	}

	// 3. Stamp player footprints (when on foot)
	if (PlayerPawn && !PlayerPawn->IsA<AWheeledVehiclePawn>())
	{
		UpdatePlayerFootprints(PlayerPawn);
	}
	else
	{
		bPlayerStepInitialized = false;
	}

	// 4. Stamp 4-wheel tire ruts for all wheeled vehicles near the player
	UpdateVehicleTracks(CenterPos);

	// 5. Stamp footprints for nearby Informant NPCs
	UpdateNpcFootprints(CenterPos);

	// 6. Slow snowfall fill-in
	ApplySnowfallDecay(DeltaTime);

	// 7. Upload to GPU (throttled smoothly at up to 60 Hz when dirty)
	UploadThrottleTimer += DeltaTime;
	if (bDirty && (bFullUploadPending || UploadThrottleTimer >= 0.016f))
	{
		UploadThrottleTimer = 0.0f;
		UploadBufferToGPU();
	}
}

void ASektorCSnowTrackManager::UpdateRollingWindow(const FVector& CenterWorldPos)
{
	const int32 NewCX = WorldToTexel(CenterWorldPos.X);
	const int32 NewCY = WorldToTexel(CenterWorldPos.Y);

	if (!bHasCenter)
	{
		CenterTexelX = NewCX;
		CenterTexelY = NewCY;
		bHasCenter = true;
		return;
	}

	const int32 DX = NewCX - CenterTexelX;
	const int32 DY = NewCY - CenterTexelY;
	if (DX == 0 && DY == 0) return;

	const int32 HalfTex = TexSize / 2;
	if (FMath::Abs(DX) >= HalfTex || FMath::Abs(DY) >= HalfTex)
	{
		// Teleport: clear entire buffer
		for (FColor& Px : CpuBuffer)
		{
			Px = FColor(0, 0, 0, 255);
		}
		CenterTexelX = NewCX;
		CenterTexelY = NewCY;
		bDirty = true;
		bFullUploadPending = true;
		return;
	}

	// Clear newly entering columns on the leading edge
	if (DX > 0)
	{
		for (int32 x = CenterTexelX + 1; x <= NewCX; ++x)
		{
			ClearColumn(WrapTexel(x + HalfTex - 2));
			ClearColumn(WrapTexel(x + HalfTex - 1));
		}
	}
	else if (DX < 0)
	{
		for (int32 x = CenterTexelX - 1; x >= NewCX; --x)
		{
			ClearColumn(WrapTexel(x - HalfTex + 2));
			ClearColumn(WrapTexel(x - HalfTex + 1));
		}
	}

	// Clear newly entering rows on the leading edge
	if (DY > 0)
	{
		for (int32 y = CenterTexelY + 1; y <= NewCY; ++y)
		{
			ClearRow(WrapTexel(y + HalfTex - 2));
			ClearRow(WrapTexel(y + HalfTex - 1));
		}
	}
	else if (DY < 0)
	{
		for (int32 y = CenterTexelY - 1; y >= NewCY; --y)
		{
			ClearRow(WrapTexel(y - HalfTex + 2));
			ClearRow(WrapTexel(y - HalfTex + 1));
		}
	}

	CenterTexelX = NewCX;
	CenterTexelY = NewCY;
}

void ASektorCSnowTrackManager::ClearColumn(int32 BufX)
{
	for (int32 y = 0; y < TexSize; ++y)
	{
		FColor& Px = CpuBuffer[y * TexSize + BufX];
		if (Px.R != 0 || Px.G != 0 || Px.B != 0)
		{
			Px = FColor(0, 0, 0, 255);
			bDirty = true;
		}
	}
}

void ASektorCSnowTrackManager::ClearRow(int32 BufY)
{
	FColor* RowPtr = &CpuBuffer[BufY * TexSize];
	for (int32 x = 0; x < TexSize; ++x)
	{
		if (RowPtr[x].R != 0 || RowPtr[x].G != 0 || RowPtr[x].B != 0)
		{
			RowPtr[x] = FColor(0, 0, 0, 255);
			bDirty = true;
		}
	}
}

void ASektorCSnowTrackManager::UpdateMPC(const FVector& CenterWorldPos)
{
	if (!SnowTracksMPC) return;
	UWorld* World = GetWorld();
	if (!World) return;

	if (UMaterialParameterCollectionInstance* MPCInst = World->GetParameterCollectionInstance(SnowTracksMPC))
	{
		MPCInst->SetVectorParameterValue(
			FName(TEXT("TrackOrigin")),
			FLinearColor(CenterWorldPos.X, CenterWorldPos.Y, TrackWorldSizeCm, SnowDepthCm));
	}
}

void ASektorCSnowTrackManager::UploadBufferToGPU()
{
	if (!TrackRenderTarget || !bBufferInitialized) return;
	if (TrackRenderTarget->SizeX != TexSize || TrackRenderTarget->SizeY != TexSize) return;

	FTextureRenderTargetResource* RTResBase = TrackRenderTarget->GameThread_GetRenderTargetResource();
	if (!RTResBase) return;

	// Copy buffer for safe async render-thread upload (4 MB, ~0.08 ms)
	TArray<FColor> UploadCopy = CpuBuffer;
	const FUpdateTextureRegion2D Region(0, 0, 0, 0, TexSize, TexSize);
	const uint32 SrcPitch = TexSize * sizeof(FColor);

	ENQUEUE_RENDER_COMMAND(SektorCUpdateSnowTracksRT)(
		[RTResBase, Region, SrcPitch, PixelData = MoveTemp(UploadCopy)](FRHICommandListImmediate& RHICmdList)
		{
			if (!RTResBase) return;
			FRHITexture* TexRHI = RTResBase->GetRenderTargetTexture();
			if (!TexRHI) return;
			RHICmdList.UpdateTexture2D(TexRHI, 0, Region, SrcPitch, reinterpret_cast<const uint8*>(PixelData.GetData()));
		});

	bDirty = false;
	bFullUploadPending = false;
}

void ASektorCSnowTrackManager::RefreshTrackedActors()
{
	UWorld* World = GetWorld();
	if (!World) return;

	// Remove stale vehicles
	TrackedVehicles.RemoveAll([](const FVehicleTrackState& S) { return !S.Vehicle.IsValid(); });
	for (TActorIterator<AWheeledVehiclePawn> It(World); It; ++It)
	{
		AWheeledVehiclePawn* Veh = *It;
		const bool bAlready = TrackedVehicles.ContainsByPredicate([Veh](const FVehicleTrackState& S) { return S.Vehicle.Get() == Veh; });
		if (!bAlready)
		{
			FVehicleTrackState State;
			State.Vehicle = Veh;
			TrackedVehicles.Add(State);
		}
	}

	// Remove stale NPCs
	TrackedNpcs.RemoveAll([](const FNpcTrackState& S) { return !S.Npc.IsValid(); });
	for (TActorIterator<ASektorCInformantNPC> It(World); It; ++It)
	{
		ASektorCInformantNPC* Npc = *It;
		const bool bAlready = TrackedNpcs.ContainsByPredicate([Npc](const FNpcTrackState& S) { return S.Npc.Get() == Npc; });
		if (!bAlready)
		{
			FNpcTrackState State;
			State.Npc = Npc;
			TrackedNpcs.Add(State);
		}
	}
}

bool ASektorCSnowTrackManager::IsPositionNearGround(const FVector& Pos, float MaxDistCm) const
{
	UWorld* World = GetWorld();
	if (!World) return true;

	FHitResult Hit;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(SnowTrackGroundCheck), false);
	const FVector Start = Pos + FVector(0.0f, 0.0f, 30.0f);
	const FVector End = Pos - FVector(0.0f, 0.0f, MaxDistCm);
	return World->LineTraceSingleByChannel(Hit, Start, End, ECC_WorldStatic, Params);
}

void ASektorCSnowTrackManager::UpdatePlayerFootprints(APawn* PlayerPawn)
{
	if (!PlayerPawn) return;

	bool bOnGround = false;
	if (ACharacter* Char = Cast<ACharacter>(PlayerPawn))
	{
		if (UCharacterMovementComponent* MoveComp = Char->GetCharacterMovement())
		{
			bOnGround = MoveComp->IsMovingOnGround();
		}
	}
	else
	{
		bOnGround = IsPositionNearGround(PlayerPawn->GetActorLocation(), 130.0f);
	}

	const FVector Pos = PlayerPawn->GetActorLocation();
	FVector2D Fwd(PlayerPawn->GetActorForwardVector().X, PlayerPawn->GetActorForwardVector().Y);
	if (!Fwd.Normalize()) Fwd = FVector2D(1.0f, 0.0f);
	const FVector2D Right(-Fwd.Y, Fwd.X);

	// Landing after jump: stamp both boots firmly
	if (bPlayerWasInAir && bOnGround)
	{
		const FVector LeftPos = Pos - FVector(Right.X * FootLateralOffsetCm, Right.Y * FootLateralOffsetCm, 0.0f);
		const FVector RightPos = Pos + FVector(Right.X * FootLateralOffsetCm, Right.Y * FootLateralOffsetCm, 0.0f);
		StampFootprint(LeftPos, Fwd, 32.0f, 15.0f, 0.96f);
		StampFootprint(RightPos, Fwd, 32.0f, 15.0f, 0.96f);
		PlayerLastStepPos = Pos;
		bPlayerStepInitialized = true;
		bPlayerWasInAir = false;
		return;
	}

	bPlayerWasInAir = !bOnGround;
	if (!bOnGround) return;

	if (!bPlayerStepInitialized)
	{
		// Initial standing footprints
		const FVector LeftPos = Pos - FVector(Right.X * FootLateralOffsetCm, Right.Y * FootLateralOffsetCm, 0.0f);
		const FVector RightPos = Pos + FVector(Right.X * FootLateralOffsetCm, Right.Y * FootLateralOffsetCm, 0.0f);
		StampFootprint(LeftPos, Fwd, 29.0f, 14.0f, 0.82f);
		StampFootprint(RightPos, Fwd, 29.0f, 14.0f, 0.82f);
		PlayerLastStepPos = Pos;
		bPlayerStepInitialized = true;
		return;
	}

	const float Dist2D = FVector::Dist2D(Pos, PlayerLastStepPos);
	if (Dist2D >= PlayerStepLengthCm && Dist2D < 600.0f)
	{
		const float Sign = bPlayerNextFootRight ? 1.0f : -1.0f;
		const FVector FootPos = Pos + FVector(Right.X * FootLateralOffsetCm * Sign, Right.Y * FootLateralOffsetCm * Sign, 0.0f);
		StampFootprint(FootPos, Fwd, 30.0f, 14.0f, 0.90f);
		bPlayerNextFootRight = !bPlayerNextFootRight;
		PlayerLastStepPos = Pos;
	}
	else if (Dist2D >= 600.0f)
	{
		PlayerLastStepPos = Pos;
	}
}

void ASektorCSnowTrackManager::UpdateVehicleTracks(const FVector& CenterWorldPos)
{
	static const FName WheelBoneNames[4] = {
		FName(TEXT("Phys_Wheel_FL")),
		FName(TEXT("Phys_Wheel_FR")),
		FName(TEXT("Phys_Wheel_BL")),
		FName(TEXT("Phys_Wheel_BR"))
	};
	static const FVector FallbackLocalOffsets[4] = {
		FVector(142.0f, -82.0f, 0.0f),
		FVector(142.0f,  82.0f, 0.0f),
		FVector(-138.0f, -82.0f, 0.0f),
		FVector(-138.0f,  82.0f, 0.0f)
	};

	const float MaxRange = TrackWorldSizeCm * 0.55f;

	for (FVehicleTrackState& State : TrackedVehicles)
	{
		AWheeledVehiclePawn* Veh = State.Vehicle.Get();
		if (!Veh) continue;

		if (FVector::Dist2D(Veh->GetActorLocation(), CenterWorldPos) > MaxRange)
		{
			for (int32 i = 0; i < 4; ++i) State.bHasPrevPos[i] = false;
			continue;
		}

		USkeletalMeshComponent* SkelMesh = Veh->GetMesh();
		const FTransform VehXform = Veh->GetActorTransform();

		for (int32 i = 0; i < 4; ++i)
		{
			FVector WheelWorldPos;
			if (SkelMesh && SkelMesh->GetBoneIndex(WheelBoneNames[i]) != INDEX_NONE)
			{
				WheelWorldPos = SkelMesh->GetBoneLocation(WheelBoneNames[i]);
			}
			else
			{
				WheelWorldPos = VehXform.TransformPosition(FallbackLocalOffsets[i]);
			}

			if (!State.bHasPrevPos[i])
			{
				State.PrevWheelPos[i] = WheelWorldPos;
				State.bHasPrevPos[i] = true;
				// Stamp initial resting tire impression
				StampTireSegment(WheelWorldPos - Veh->GetActorForwardVector() * 14.0f,
				                 WheelWorldPos + Veh->GetActorForwardVector() * 14.0f,
				                 TireWidthCm, 0.92f);
				continue;
			}

			const float MovedCm = FVector::Dist2D(WheelWorldPos, State.PrevWheelPos[i]);
			if (MovedCm >= 2.5f && MovedCm < 400.0f)
			{
				State.WheelTravelDist[i] += MovedCm;
				// Subtle tire tread depth modulation (0.90..1.00)
				const float TreadMod = 0.92f + 0.08f * FMath::Sin(State.WheelTravelDist[i] * 0.35f);
				StampTireSegment(State.PrevWheelPos[i], WheelWorldPos, TireWidthCm, TreadMod);
				State.PrevWheelPos[i] = WheelWorldPos;
			}
			else if (MovedCm >= 400.0f)
			{
				State.PrevWheelPos[i] = WheelWorldPos;
			}
		}
	}
}

void ASektorCSnowTrackManager::UpdateNpcFootprints(const FVector& CenterWorldPos)
{
	for (FNpcTrackState& State : TrackedNpcs)
	{
		ASektorCInformantNPC* Npc = State.Npc.Get();
		if (!Npc) continue;

		const FVector Pos = Npc->GetActorLocation();
		if (FVector::Dist2D(Pos, CenterWorldPos) > NpcTrackRadiusCm)
		{
			State.bInitialized = false;
			continue;
		}

		if (!State.bInitialized)
		{
			State.LastStepPos = Pos;
			State.bInitialized = true;
			continue;
		}

		const float Dist2D = FVector::Dist2D(Pos, State.LastStepPos);
		if (Dist2D >= 62.0f && Dist2D < 500.0f)
		{
			FVector2D Fwd(Npc->GetActorForwardVector().X, Npc->GetActorForwardVector().Y);
			if (!Fwd.Normalize()) Fwd = FVector2D(1.0f, 0.0f);
			const FVector2D Right(-Fwd.Y, Fwd.X);
			const float Sign = State.bNextFootRight ? 1.0f : -1.0f;
			const FVector FootPos = Pos + FVector(Right.X * 12.0f * Sign, Right.Y * 12.0f * Sign, 0.0f);
			StampFootprint(FootPos, Fwd, 28.0f, 13.0f, 0.85f);
			State.bNextFootRight = !State.bNextFootRight;
			State.LastStepPos = Pos;
		}
		else if (Dist2D >= 500.0f)
		{
			State.LastStepPos = Pos;
		}
	}
}

void ASektorCSnowTrackManager::StampFootprint(
	const FVector& WorldPos, const FVector2D& ForwardDir,
	float LengthCm, float WidthCm, float Depth)
{
	EnsureAssetsLoaded();

	FVector2D Fwd = ForwardDir;
	if (!Fwd.Normalize()) Fwd = FVector2D(1.0f, 0.0f);
	const FVector2D Right(-Fwd.Y, Fwd.X);

	const float TexelSizeCm = TrackWorldSizeCm / static_cast<float>(TexSize);
	const float HalfLen = LengthCm * 0.5f;
	const float HalfWid = WidthCm * 0.5f;
	const float RimPadCm = 8.0f;
	const float MaxRadiusCm = FMath::Max(HalfLen, HalfWid) + RimPadCm;
	const int32 RadiusTex = FMath::CeilToInt(MaxRadiusCm / TexelSizeCm);

	const int32 BaseTX = WorldToTexel(WorldPos.X);
	const int32 BaseTY = WorldToTexel(WorldPos.Y);

	for (int32 dy = -RadiusTex; dy <= RadiusTex; ++dy)
	{
		for (int32 dx = -RadiusTex; dx <= RadiusTex; ++dx)
		{
			const int32 tx = BaseTX + dx;
			const int32 ty = BaseTY + dy;
			const float wx = (static_cast<float>(tx) + 0.5f) * TexelSizeCm;
			const float wy = (static_cast<float>(ty) + 0.5f) * TexelSizeCm;

			const FVector2D Rel(wx - WorldPos.X, wy - WorldPos.Y);
			const float Along = FVector2D::DotProduct(Rel, Fwd);
			const float Across = FVector2D::DotProduct(Rel, Right);

			// Slight boot sole waist narrowing in the middle
			const float NormAlong = Along / HalfLen;
			const float SoleFactor = 1.0f - 0.12f * FMath::Exp(-NormAlong * NormAlong * 6.0f);
			const float NormAcross = Across / (HalfWid * SoleFactor);
			const float DistSq = NormAlong * NormAlong + NormAcross * NormAcross;

			if (DistSq <= 1.0f)
			{
				// Smooth flat-bottom boot impression
				const float Edge = FMath::SmoothStep(1.0f, 0.25f, FMath::Sqrt(DistSq));
				const uint8 DVal = static_cast<uint8>(FMath::Clamp(Edge * Depth * 255.0f, 0.0f, 255.0f));
				WritePixelMax(WrapTexel(tx), WrapTexel(ty), DVal, 0, 0);
			}
			else if (DistSq <= 2.35f)
			{
				// Soft pushed-up snow rim around the boot print
				const float d = FMath::Sqrt(DistSq);
				const float RimWave = FMath::Sin(FMath::Clamp((d - 1.0f) / 0.53f, 0.0f, 1.0f) * PI);
				const uint8 RVal = static_cast<uint8>(FMath::Clamp(RimWave * Depth * 125.0f, 0.0f, 255.0f));
				if (RVal > 2)
				{
					WritePixelMax(WrapTexel(tx), WrapTexel(ty), 0, RVal, 0);
				}
			}
		}
	}
}

void ASektorCSnowTrackManager::StampTireSegment(
	const FVector& StartPos, const FVector& EndPos,
	float WidthCm, float Depth)
{
	EnsureAssetsLoaded();

	const float TexelSizeCm = TrackWorldSizeCm / static_cast<float>(TexSize);
	const float HalfW = WidthCm * 0.5f;
	const float RimPad = 10.0f;
	const float OuterR = HalfW + RimPad;

	const FVector2D A(StartPos.X, StartPos.Y);
	const FVector2D B(EndPos.X, EndPos.Y);
	const FVector2D AB = B - A;
	const float LenSq = AB.SizeSquared();

	const float MinX = FMath::Min(A.X, B.X) - OuterR;
	const float MaxX = FMath::Max(A.X, B.X) + OuterR;
	const float MinY = FMath::Min(A.Y, B.Y) - OuterR;
	const float MaxY = FMath::Max(A.Y, B.Y) + OuterR;

	const int32 TX0 = WorldToTexel(MinX);
	const int32 TX1 = WorldToTexel(MaxX);
	const int32 TY0 = WorldToTexel(MinY);
	const int32 TY1 = WorldToTexel(MaxY);

	for (int32 ty = TY0; ty <= TY1; ++ty)
	{
		const float wy = (static_cast<float>(ty) + 0.5f) * TexelSizeCm;
		for (int32 tx = TX0; tx <= TX1; ++tx)
		{
			const float wx = (static_cast<float>(tx) + 0.5f) * TexelSizeCm;
			const FVector2D P(wx, wy);

			float t = 0.0f;
			if (LenSq > 0.001f)
			{
				t = FMath::Clamp(FVector2D::DotProduct(P - A, AB) / LenSq, 0.0f, 1.0f);
			}
			const FVector2D Closest = A + AB * t;
			const float Dist = FVector2D::Distance(P, Closest);

			if (Dist <= HalfW)
			{
				// Crisp deep rut with slight double-groove winter tread
				const float NormD = Dist / HalfW;
				const float Profile = FMath::SmoothStep(1.0f, 0.65f, NormD);
				const float Groove = 0.90f + 0.10f * FMath::Cos(NormD * PI * 3.0f);
				const uint8 DVal = static_cast<uint8>(FMath::Clamp(Profile * Groove * Depth * 255.0f, 0.0f, 255.0f));
				const uint8 TVal = static_cast<uint8>(FMath::Clamp(Profile * 255.0f, 0.0f, 255.0f));
				WritePixelMax(WrapTexel(tx), WrapTexel(ty), DVal, 0, TVal);
			}
			else if (Dist <= OuterR)
			{
				// Displaced snow ridge along both sides of the tire track
				const float u = (Dist - HalfW) / RimPad;
				const float RimWave = FMath::Sin(FMath::Clamp(u, 0.0f, 1.0f) * PI);
				const uint8 RVal = static_cast<uint8>(FMath::Clamp(RimWave * Depth * 195.0f, 0.0f, 255.0f));
				if (RVal > 2)
				{
					WritePixelMax(WrapTexel(tx), WrapTexel(ty), 0, RVal, 0);
				}
			}
		}
	}
}

void ASektorCSnowTrackManager::ApplySnowfallDecay(float DeltaTime)
{
	if (SnowfallFillTimeSec <= 0.0f || !bBufferInitialized) return;

	const float StepInterval = SnowfallFillTimeSec / 255.0f;
	DecayAccumulator += DeltaTime;
	if (DecayAccumulator < StepInterval) return;

	const int32 Steps = FMath::Clamp(FMath::FloorToInt(DecayAccumulator / StepInterval), 1, 8);
	DecayAccumulator -= Steps * StepInterval;

	bool bAnyDecayed = false;
	for (FColor& Px : CpuBuffer)
	{
		if (Px.R > 0)
		{
			Px.R = (Px.R > Steps) ? static_cast<uint8>(Px.R - Steps) : 0;
			bAnyDecayed = true;
		}
		if (Px.G > 0)
		{
			Px.G = (Px.G > Steps) ? static_cast<uint8>(Px.G - Steps) : 0;
			bAnyDecayed = true;
		}
		if (Px.B > 0)
		{
			Px.B = (Px.B > Steps) ? static_cast<uint8>(Px.B - Steps) : 0;
			bAnyDecayed = true;
		}
	}

	if (bAnyDecayed)
	{
		bDirty = true;
	}
}

void ASektorCSnowTrackManager::StampTestPatternAt(const FVector& WorldCenter)
{
	EnsureAssetsLoaded();
	UpdateRollingWindow(WorldCenter);
	UpdateMPC(WorldCenter);

	// Stamp 4 footsteps + 2 parallel tire tracks for verification
	const FVector2D Fwd(1.0f, 0.0f);
	for (int32 i = 0; i < 4; ++i)
	{
		const float Side = (i % 2 == 0) ? -13.0f : 13.0f;
		StampFootprint(WorldCenter + FVector(i * 58.0f, Side, 0.0f), Fwd, 30.0f, 14.0f, 0.92f);
	}
	StampTireSegment(WorldCenter + FVector(-200.0f, 120.0f, 0.0f), WorldCenter + FVector(200.0f, 120.0f, 0.0f), TireWidthCm, 1.0f);
	StampTireSegment(WorldCenter + FVector(-200.0f, 280.0f, 0.0f), WorldCenter + FVector(200.0f, 280.0f, 0.0f), TireWidthCm, 1.0f);
	bFullUploadPending = true;
	UploadBufferToGPU();
}
