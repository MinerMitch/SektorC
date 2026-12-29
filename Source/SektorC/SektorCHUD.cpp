#include "SektorCHUD.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "SektorCDayNightManager.h"
#include "SektorCFalseTrail.h"
#include "SektorCInformantNPC.h"
#include "SektorCMissionSubsystem.h"
#include "SektorCPlayerController.h"
#include "SektorCSurveillanceCamera.h"
#include "SektorCSurveillanceSubsystem.h"
#include "SektorCTraversalComponent.h"
#include "UObject/ConstructorHelpers.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "WheeledVehiclePawn.h"

#include "HAL/IConsoleManager.h"
// GE65: story missions (Camila/Kaestner) switch -> console var sc.StoryMissions (0=aus, 1=an)
static bool SC_StoryOn_HUD()
{
	static IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("sc.StoryMissions"));
	return V && V->GetInt() != 0;
}


namespace
{
	constexpr float kMinimapMinWorldX = -1035000.f;
	constexpr float kMinimapMaxWorldX =   245000.f;
	constexpr float kMinimapMinWorldY = -2240000.f;
	constexpr float kMinimapMaxWorldY =   320000.f;
	constexpr float kMinimapWorldSpanX = kMinimapMaxWorldX - kMinimapMinWorldX;
	constexpr float kMinimapWorldSpanY = kMinimapMaxWorldY - kMinimapMinWorldY;

	void DrawFilledTriangle(UCanvas* Canvas, const FVector2D& A, const FVector2D& B, const FVector2D& C, const FLinearColor& Color)
	{
		if (!Canvas)
		{
			return;
		}
		FCanvasUVTri Tri;
		Tri.V0_Pos = A;
		Tri.V1_Pos = B;
		Tri.V2_Pos = C;
		Tri.V0_UV = FVector2D::ZeroVector;
		Tri.V1_UV = FVector2D::ZeroVector;
		Tri.V2_UV = FVector2D::ZeroVector;
		Tri.V0_Color = Color;
		Tri.V1_Color = Color;
		Tri.V2_Color = Color;
		TArray<FCanvasUVTri> Tris;
		Tris.Add(Tri);
		Canvas->K2_DrawTriangle(nullptr, Tris);
	}

	void DrawFilledDiamond(UCanvas* Canvas, const FVector2D& Center, float HalfSize, const FLinearColor& Color)
	{
		const FVector2D Top(Center.X, Center.Y - HalfSize);
		const FVector2D Right(Center.X + HalfSize, Center.Y);
		const FVector2D Bottom(Center.X, Center.Y + HalfSize);
		const FVector2D Left(Center.X - HalfSize, Center.Y);
		DrawFilledTriangle(Canvas, Top, Right, Bottom, Color);
		DrawFilledTriangle(Canvas, Top, Bottom, Left, Color);
	}

	void DrawCircleOutline(UCanvas* Canvas, const FVector2D& Center, float Radius, int32 Segments, float Thickness, const FLinearColor& Color)
	{
		if (!Canvas || Segments < 3 || Radius <= 0.5f)
		{
			return;
		}
		const float Step = (2.f * PI) / static_cast<float>(Segments);
		FVector2D Prev(Center.X + Radius, Center.Y);
		for (int32 i = 1; i <= Segments; ++i)
		{
			const float Angle = Step * static_cast<float>(i);
			const FVector2D Curr(Center.X + FMath::Cos(Angle) * Radius, Center.Y + FMath::Sin(Angle) * Radius);
			Canvas->K2_DrawLine(Prev, Curr, Thickness, Color);
			Prev = Curr;
		}
	}

	bool IsInformantActivelyReporting(const ASektorCInformantNPC* NPC)
	{
		if (!NPC)
		{
			return false;
		}
		TArray<UStaticMeshComponent*> Meshes;
		NPC->GetComponents<UStaticMeshComponent>(Meshes);
		for (UStaticMeshComponent* Mesh : Meshes)
		{
			if (!Mesh || !Mesh->IsVisible())
			{
				continue;
			}
			if (UMaterialInstanceDynamic* MID = Cast<UMaterialInstanceDynamic>(Mesh->GetMaterial(0)))
			{
				const FLinearColor Col = MID->K2_GetVectorParameterValue(TEXT("Color"));
				if (Col.R > 0.95f && Col.G < 0.14f && Col.B < 0.14f)
				{
					return true;
				}
			}
		}
		return false;
	}
}

ASektorCHUD::ASektorCHUD()
{
	static ConstructorHelpers::FObjectFinder<UTexture2D> MinimapTexFinder(
		TEXT("/Game/SektorC/UI/T_Minimap_Chemnitz_Leipzig.T_Minimap_Chemnitz_Leipzig"));
	if (MinimapTexFinder.Succeeded())
	{
		MinimapTexture = MinimapTexFinder.Object;
	}
}

void ASektorCHUD::DrawHUD()
{
	Super::DrawHUD();

	if (!Canvas)
	{
		return;
	}

	UFont* Font = GEngine ? GEngine->GetMediumFont() : nullptr;
	UFont* SmallFont = GEngine ? GEngine->GetSmallFont() : Font;
	if (!Font)
	{
		return;
	}

	// 1) Surveillance, Shadow Protocol, Directional Mic & Third-Person Minimap HUD
	if (UWorld* World = GetWorld())
	{
		USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>();
		const bool bStoryOn = SC_StoryOn_HUD(); // GE65
		if (Sub && bStoryOn)
		{
			DrawSurveillancePanels(Sub, Font, SmallFont);
		}
		DrawMinimap(bStoryOn ? Sub : nullptr, Font, SmallFont);
		UFont* LargeFont = GEngine ? GEngine->GetLargeFont() : Font;
		DrawVehicleSpeedometer(LargeFont ? LargeFont : Font, Font, SmallFont, bStoryOn);
		DrawMissionPanel(Font, SmallFont, bStoryOn);
		DrawInteractionPrompt(Font, SmallFont);
		DrawTeleportHint(Font);
	}

	// 2) Existing Traversal Hint Pill (bottom-center, preserved unchanged)
	ASektorCPlayerController* PC = Cast<ASektorCPlayerController>(GetOwningPlayerController());
	if (!PC)
	{
		return;
	}

	USektorCTraversalComponent* Traversal = PC->GetTraversalComponent();
	if (!Traversal)
	{
		return;
	}

	const FString Hint = Traversal->GetHUDHintText();
	if (Hint.IsEmpty())
	{
		return;
	}

	const float TextScale = 1.15f;
	float TextW = 0.f;
	float TextH = 0.f;
	GetTextSize(Hint, TextW, TextH, Font, TextScale);

	const float PadX = 22.f;
	const float PadY = 10.f;
	const float BoxW = TextW + PadX * 2.f;
	const float BoxH = TextH + PadY * 2.f;
	const float BoxX = (Canvas->SizeX - BoxW) * 0.5f;
	const float BoxY = Canvas->SizeY - BoxH - 46.f;

	DrawRect(FLinearColor(0.03f, 0.03f, 0.04f, 0.72f), BoxX, BoxY, BoxW, BoxH);
	DrawRect(FLinearColor(0.92f, 0.68f, 0.18f, 0.88f), BoxX, BoxY, BoxW, 2.f);
	DrawText(Hint, FLinearColor(0.96f, 0.95f, 0.92f, 0.98f), BoxX + PadX, BoxY + PadY, Font, TextScale, false);
}

void ASektorCHUD::DrawSurveillancePanels(USektorCSurveillanceSubsystem* Sub, UFont* Font, UFont* SmallFont)
{
	const float W = Canvas->SizeX;
	const float H = Canvas->SizeY;

	const FLinearColor PanelBg(0.03f, 0.03f, 0.05f, 0.78f);
	const FLinearColor TextLight(0.95f, 0.94f, 0.90f, 0.98f);
	const FLinearColor TextMuted(0.72f, 0.73f, 0.76f, 0.92f);

	// --- TOP-LEFT: Dr. Kaestners Verdachts-Meter & Social Score ---
	{
		const float X = 24.f;
		const float Y = 22.f;
		const float BoxW = 340.f;
		const float BoxH = 98.f;

		const float Susp = Sub->GetKaestnerSuspicion();
		FLinearColor AccentColor(0.24f, 0.85f, 0.45f, 0.95f);
		if (Susp >= 70.f)      AccentColor = FLinearColor(0.96f, 0.16f, 0.14f, 0.98f);
		else if (Susp >= 45.f) AccentColor = FLinearColor(0.98f, 0.46f, 0.14f, 0.96f);
		else if (Susp >= 20.f) AccentColor = FLinearColor(0.95f, 0.75f, 0.16f, 0.95f);

		DrawRect(PanelBg, X, Y, BoxW, BoxH);
		DrawRect(AccentColor, X, Y, BoxW, 2.5f);

		const FString Title = FString::Printf(TEXT("DR. KÄSTNERS VERDACHT   %.0f%%"), Susp);
		DrawText(Title, TextLight, X + 14.f, Y + 10.f, Font, 0.95f, false);

		// Progress bar
		const float BarX = X + 14.f;
		const float BarY = Y + 34.f;
		const float BarW = BoxW - 28.f;
		const float BarH = 12.f;
		DrawRect(FLinearColor(0.12f, 0.12f, 0.15f, 0.90f), BarX, BarY, BarW, BarH);
		DrawRect(AccentColor, BarX, BarY, BarW * FMath::Clamp(Susp / 100.f, 0.f, 1.f), BarH);

		// Escalation level
		DrawText(Sub->GetSuspicionLevelLabel(), AccentColor, X + 14.f, Y + 52.f, SmallFont, 0.95f, false);

		// Social score line
		FString SocialLine = FString::Printf(TEXT("Social Score: %.0f / 100"), Sub->GetSocialScore());
		if (Sub->IsSocialScoreWashed())
		{
			const int32 Secs = FMath::CeilToInt(Sub->GetSocialScoreWashTimeRemaining());
			SocialLine += FString::Printf(TEXT("  [WEISSGEWASCHEN %d:%02d]"), Secs / 60, Secs % 60);
		}
		DrawText(SocialLine, Sub->IsSocialScoreWashed() ? FLinearColor(0.24f, 0.92f, 0.80f, 1.f) : TextMuted, X + 14.f, Y + 72.f, SmallFont, 0.92f, false);
	}

	// --- TOP-RIGHT: Camilas Schattenprotokoll & Kamera-Score ---
	{
		const float BoxW = 350.f;
		const float BoxH = 98.f;
		const float X = W - BoxW - 24.f;
		const float Y = 22.f;

		const bool bOverlay = Sub->IsShadowProtocolOverlayActive();
		const FLinearColor CyanAccent = bOverlay ? FLinearColor(0.14f, 0.90f, 0.98f, 0.98f) : FLinearColor(0.55f, 0.68f, 0.78f, 0.85f);

		DrawRect(PanelBg, X, Y, BoxW, BoxH);
		DrawRect(CyanAccent, X, Y, BoxW, 2.5f);

		const FString Header = FString::Printf(TEXT("CAMILAS SCHATTENPROTOKOLL  [%s]"), bOverlay ? TEXT("SCAN AN") : TEXT("BEREIT"));
		DrawText(Header, CyanAccent, X + 14.f, Y + 10.f, Font, 0.90f, false);

		const FString ScoreLine = FString::Printf(TEXT("Kamera-Score: %d"), Sub->GetCamilaCameraScore());
		DrawText(ScoreLine, TextLight, X + 14.f, Y + 34.f, Font, 0.92f, false);

		const FString StatsLine = FString::Printf(TEXT("Kameras gehackt: %d/%d   ·   Enttarnt: %d/%d"),
			Sub->GetHackedCameraCount(), Sub->GetTotalCameraCount(),
			Sub->GetExposedInformantCount(), Sub->GetTotalHostileInformantCount());
		DrawText(StatsLine, TextMuted, X + 14.f, Y + 56.f, SmallFont, 0.92f, false);

		const float Cd = Sub->GetShadowProtocolCooldown();
		const FString StatusLine = (Cd > 0.f)
			? FString::Printf(TEXT("Hack-Cooldown: %.1fs   ·   Fährte-CD: %.1fs"), Cd, Sub->GetFalseTrailCooldown())
			: FString::Printf(TEXT("Eingriff [T] bereit   ·   Fährte [G] %s"),
				Sub->GetFalseTrailCooldown() > 0.f ? *FString::Printf(TEXT("%.1fs"), Sub->GetFalseTrailCooldown()) : TEXT("bereit"));
		DrawText(StatusLine, TextMuted, X + 14.f, Y + 74.f, SmallFont, 0.90f, false);
	}

	// --- TOP-CENTER: Dynamic Alert / Event Banner ---
	const FString AlertMsg = Sub->GetLatestAlertMessage();
	if (!AlertMsg.IsEmpty())
	{
		float TW = 0.f, TH = 0.f;
		GetTextSize(AlertMsg, TW, TH, Font, 1.0f);
		const float BW = TW + 36.f;
		const float BH = TH + 18.f;
		const float BX = (W - BW) * 0.5f;
		const float BY = 24.f;
		DrawRect(FLinearColor(0.04f, 0.04f, 0.06f, 0.85f), BX, BY, BW, BH);
		DrawRect(Sub->GetLatestAlertColor(), BX, BY, BW, 2.5f);
		DrawText(AlertMsg, Sub->GetLatestAlertColor(), BX + 18.f, BY + 9.f, Font, 1.0f, false);
	}

	// --- CENTER-LOWER: Seebenisch Directional Microphone Overlay ---
	if (Sub->IsDirectionalMicActive())
	{
		const float BoxW = 620.f;
		const float BoxH = 104.f;
		const float X = (W - BoxW) * 0.5f;
		const float Y = H - BoxH - 118.f;

		const FLinearColor MicCyan(0.18f, 0.90f, 0.96f, 0.96f);
		DrawRect(FLinearColor(0.02f, 0.04f, 0.06f, 0.86f), X, Y, BoxW, BoxH);
		DrawRect(MicCyan, X, Y, BoxW, 2.5f);

		const FString MicTitle = FString::Printf(TEXT("SEEBENISCH-RICHTMIKROFON  ·  %s"), *Sub->GetMicTargetLabel());
		DrawText(MicTitle, MicCyan, X + 16.f, Y + 10.f, Font, 0.92f, false);

		// Signal strength bar
		const float SigBarX = X + 16.f;
		const float SigBarY = Y + 34.f;
		const float SigBarW = 260.f;
		DrawRect(FLinearColor(0.10f, 0.14f, 0.18f, 0.9f), SigBarX, SigBarY, SigBarW, 10.f);
		DrawRect(MicCyan, SigBarX, SigBarY, SigBarW * FMath::Clamp(Sub->GetMicSignalStrength(), 0.f, 1.f), 10.f);
		DrawText(TEXT("SIGNAL"), TextMuted, SigBarX + SigBarW + 8.f, SigBarY - 3.f, SmallFont, 0.85f, false);

		// Scan / Expose progress bar
		const float ProgX = X + 350.f;
		const float ProgW = 250.f;
		const float Prog = FMath::Clamp(Sub->GetMicScanProgress(), 0.f, 1.f);
		DrawRect(FLinearColor(0.10f, 0.14f, 0.18f, 0.9f), ProgX, SigBarY, ProgW, 10.f);
		DrawRect(Prog >= 1.f ? FLinearColor(0.98f, 0.28f, 0.20f, 1.f) : FLinearColor(0.96f, 0.76f, 0.18f, 1.f), ProgX, SigBarY, ProgW * Prog, 10.f);

		// Intercepted subtitle
		DrawText(Sub->GetMicSubtitle(), TextLight, X + 16.f, Y + 58.f, SmallFont, 0.95f, false);
	}

	// --- BOTTOM-LEFT: Compact Stealth Controls Legend ---
	{
		const FString Legend = TEXT("[Q] Schattenprotokoll-Scan   [T] Kamera-Hack / Score-Wäsche   [RMB / R] Richtmikrofon   [G] Falsche Fährte");
		float LW = 0.f, LH = 0.f;
		GetTextSize(Legend, LW, LH, SmallFont, 0.90f);
		const float X = 24.f;
		const float Y = H - LH - 20.f;
		DrawRect(FLinearColor(0.03f, 0.03f, 0.05f, 0.65f), X - 8.f, Y - 5.f, LW + 16.f, LH + 10.f);
		DrawText(Legend, TextMuted, X, Y, SmallFont, 0.90f, false);
	}
}

void ASektorCHUD::DrawMinimap(USektorCSurveillanceSubsystem* Sub, UFont* Font, UFont* SmallFont)
{
	const bool bStoryMarkers = SC_StoryOn_HUD(); // GE65
	UWorld* World = GetWorld();
	APlayerController* PC = GetOwningPlayerController();
	if (!World || !PC)
	{
		return;
	}

	APawn* PlayerPawn = PC->GetPawn();
	if (!PlayerPawn)
	{
		return;
	}

	// Lazy-load texture fallback (helpful right after Live Coding hot-reload)
	if (!MinimapTexture && !bTriedLazyLoadMinimap)
	{
		bTriedLazyLoadMinimap = true;
		MinimapTexture = LoadObject<UTexture2D>(nullptr, TEXT("/Game/SektorC/UI/T_Minimap_Chemnitz_Leipzig.T_Minimap_Chemnitz_Leipzig"));
	}

	const float W = Canvas->SizeX;
	const float H = Canvas->SizeY;

	// Dynamic GTA 5/6-style speed-dependent zoom: +/- 120 m on foot, smoothly zooming out up to +/- 270 m (2.25x) when driving fast
	const bool bInVehicle = (Cast<AWheeledVehiclePawn>(PlayerPawn) != nullptr);
	const float SpeedCmPerSec = PlayerPawn->GetVelocity().Size2D();
	const float SpeedKmh = SpeedCmPerSec * 0.036f;

	float TargetRadiusCm = 12000.f;
	if (bInVehicle)
	{
		const float SpeedAlpha = FMath::Clamp(SpeedKmh / 140.f, 0.f, 1.f);
		const float SmoothAlpha = FMath::InterpEaseOut(0.f, 1.f, SpeedAlpha, 1.35f);
		TargetRadiusCm = FMath::Lerp(12500.f, 27000.f, SmoothAlpha);
	}
	else if (SpeedKmh > 25.f)
	{
		TargetRadiusCm = FMath::GetMappedRangeValueClamped(FVector2D(25.f, 75.f), FVector2D(12000.f, 20000.f), SpeedKmh);
	}

	const float DeltaTime = FMath::Clamp(World->GetDeltaSeconds(), 0.001f, 0.1f);
	CurrentMinimapRadiusCm = FMath::FInterpTo(CurrentMinimapRadiusCm, TargetRadiusCm, DeltaTime, 2.8f);
	const float RadiusCm = FMath::Max(6000.f, CurrentMinimapRadiusCm);

	// Layout: Bottom-right corner with clean 24 px margin
	const float MapSize = FMath::Clamp(H * 0.225f, 200.f, 256.f);
	const float FooterH = 24.f;
	const float Border = 2.f;
	const float Margin = 24.f;

	const float MapX = W - MapSize - Margin;
	const float MapY = H - MapSize - FooterH - Margin;
	const float MapCenterX = MapX + MapSize * 0.5f;
	const float MapCenterY = MapY + MapSize * 0.5f;

	const float TimeSec = World->GetTimeSeconds();
	const float Susp = Sub ? Sub->GetKaestnerSuspicion() : 0.f;
	const bool bScanOverlay = Sub ? Sub->IsShadowProtocolOverlayActive() : false;

	// Noir frame background
	DrawRect(FLinearColor(0.03f, 0.035f, 0.05f, 0.88f), MapX - 4.f, MapY - 4.f, MapSize + 8.f, MapSize + FooterH + 8.f);

	// Map canvas backing (#15181E)
	DrawRect(FLinearColor(0.082f, 0.094f, 0.118f, 0.96f), MapX, MapY, MapSize, MapSize);

	const FVector PlayerLoc = PlayerPawn->GetActorLocation();

	// 1) Draw exact cropped 2K map texture (with UV clipping for world edges) or procedural grid fallback
	if (MinimapTexture)
	{
		const float RawU0 = (PlayerLoc.X - RadiusCm - kMinimapMinWorldX) / kMinimapWorldSpanX;
		const float RawU1 = (PlayerLoc.X + RadiusCm - kMinimapMinWorldX) / kMinimapWorldSpanX;
		const float RawV0 = (PlayerLoc.Y - RadiusCm - kMinimapMinWorldY) / kMinimapWorldSpanY;
		const float RawV1 = (PlayerLoc.Y + RadiusCm - kMinimapMinWorldY) / kMinimapWorldSpanY;

		const float ClampedU0 = FMath::Clamp(RawU0, 0.f, 1.f);
		const float ClampedU1 = FMath::Clamp(RawU1, 0.f, 1.f);
		const float ClampedV0 = FMath::Clamp(RawV0, 0.f, 1.f);
		const float ClampedV1 = FMath::Clamp(RawV1, 0.f, 1.f);

		if (ClampedU1 > ClampedU0 && ClampedV1 > ClampedV0)
		{
			const float SpanU = FMath::Max(KINDA_SMALL_NUMBER, RawU1 - RawU0);
			const float SpanV = FMath::Max(KINDA_SMALL_NUMBER, RawV1 - RawV0);

			const float DrawX = MapX + ((ClampedU0 - RawU0) / SpanU) * MapSize;
			const float DrawY = MapY + ((ClampedV0 - RawV0) / SpanV) * MapSize;
			const float DrawW = ((ClampedU1 - ClampedU0) / SpanU) * MapSize;
			const float DrawH = ((ClampedV1 - ClampedV0) / SpanV) * MapSize;

			Canvas->K2_DrawTexture(
				MinimapTexture,
				FVector2D(DrawX, DrawY),
				FVector2D(DrawW, DrawH),
				FVector2D(ClampedU0, ClampedV0),
				FVector2D(ClampedU1 - ClampedU0, ClampedV1 - ClampedV0),
				FLinearColor(1.f, 1.f, 1.f, 0.96f),
				BLEND_Translucent,
				0.f,
				FVector2D(0.5f, 0.5f));
		}
	}
	else
	{
		// Safe procedural tactical grid fallback
		const float GridStepCm = 5000.f; // 50 m
		const float FirstX = FMath::FloorToFloat((PlayerLoc.X - RadiusCm) / GridStepCm) * GridStepCm;
		const float FirstY = FMath::FloorToFloat((PlayerLoc.Y - RadiusCm) / GridStepCm) * GridStepCm;
		const FLinearColor GridCol(0.24f, 0.28f, 0.34f, 0.45f);
		for (float GX = FirstX; GX <= PlayerLoc.X + RadiusCm; GX += GridStepCm)
		{
			const float SX = MapCenterX + ((GX - PlayerLoc.X) / RadiusCm) * (MapSize * 0.5f);
			if (SX >= MapX && SX <= MapX + MapSize)
			{
				Canvas->K2_DrawLine(FVector2D(SX, MapY), FVector2D(SX, MapY + MapSize), 1.f, GridCol);
			}
		}
		for (float GY = FirstY; GY <= PlayerLoc.Y + RadiusCm; GY += GridStepCm)
		{
			const float SY = MapCenterY + ((GY - PlayerLoc.Y) / RadiusCm) * (MapSize * 0.5f);
			if (SY >= MapY && SY <= MapY + MapSize)
			{
				Canvas->K2_DrawLine(FVector2D(MapX, SY), FVector2D(MapX + MapSize, SY), 1.f, GridCol);
			}
		}
	}

	// Subtle cyan scan-tint overlay when Camila's Shadow Protocol is active
	if (bScanOverlay)
	{
		DrawRect(FLinearColor(0.06f, 0.32f, 0.40f, 0.14f), MapX, MapY, MapSize, MapSize);
	}

	// Helper: World XY -> Minimap screen coordinates (clipped or edge-clamped)
	const float IconPad = 6.f;
	const float HalfInner = MapSize * 0.5f - IconPad;
	auto WorldToMinimap = [&](const FVector& WorldPos, FVector2D& OutPos, bool bClampToEdge) -> bool
	{
		const float NormX = (WorldPos.X - PlayerLoc.X) / RadiusCm;
		const float NormY = (WorldPos.Y - PlayerLoc.Y) / RadiusCm;
		const float Dx = NormX * (MapSize * 0.5f);
		const float Dy = NormY * (MapSize * 0.5f);

		const bool bInside = (FMath::Abs(Dx) <= HalfInner && FMath::Abs(Dy) <= HalfInner);
		if (!bInside && !bClampToEdge)
		{
			return false;
		}

		float ClampedDx = Dx;
		float ClampedDy = Dy;
		if (!bInside)
		{
			const float Scale = FMath::Min(HalfInner / FMath::Max(1.f, FMath::Abs(Dx)), HalfInner / FMath::Max(1.f, FMath::Abs(Dy)));
			ClampedDx = Dx * Scale;
			ClampedDy = Dy * Scale;
		}

		OutPos = FVector2D(MapCenterX + ClampedDx, MapCenterY + ClampedDy);
		return true;
	};

	// 2) Active False Trails (pulsing cyan ring)
	if (bStoryMarkers) // GE65
	for (TActorIterator<ASektorCFalseTrail> It(World); It; ++It)
	{
		ASektorCFalseTrail* Trail = *It;
		if (!IsValid(Trail))
		{
			continue;
		}
		FVector2D Pos;
		if (WorldToMinimap(Trail->GetActorLocation(), Pos, false))
		{
			const float Pulse = 0.5f + 0.5f * FMath::Sin(TimeSec * 6.5f);
			const float RingR = FMath::Lerp(6.f, 13.f, Pulse);
			const float MaxAllowedR = FMath::Min(FMath::Min(Pos.X - MapX - 2.f, MapX + MapSize - Pos.X - 2.f),
				FMath::Min(Pos.Y - MapY - 2.f, MapY + MapSize - Pos.Y - 2.f));
			const float ClampedR = FMath::Min(RingR, FMath::Max(2.f, MaxAllowedR));

			DrawCircleOutline(Canvas, Pos, ClampedR, 14, 1.8f, FLinearColor(0.14f, 0.92f, 0.98f, 0.92f - 0.35f * Pulse));
			DrawRect(FLinearColor(0.20f, 0.96f, 1.0f, 0.98f), Pos.X - 2.5f, Pos.Y - 2.5f, 5.f, 5.f);
		}
	}

	// 3) Surveillance Cameras (live color + heading tick; highlighted in Shadow Protocol scan)
	if (bStoryMarkers) // GE65
	for (TActorIterator<ASektorCSurveillanceCamera> It(World); It; ++It)
	{
		ASektorCSurveillanceCamera* Cam = *It;
		if (!IsValid(Cam))
		{
			continue;
		}
		FVector2D Pos;
		if (!WorldToMinimap(Cam->GetActorLocation(), Pos, false))
		{
			continue;
		}

		FLinearColor CamCol(0.24f, 0.86f, 0.45f, 0.94f); // Normal = Green
		switch (Cam->GetCameraState())
		{
		case ESektorCCameraState::Alert:
			CamCol = FLinearColor(0.96f, 0.78f, 0.16f, 0.98f); // Yellow
			break;
		case ESektorCCameraState::Alarm:
			CamCol = FLinearColor(0.98f, 0.18f, 0.15f, 0.75f + 0.25f * FMath::Sin(TimeSec * 12.f)); // Blinking Red
			break;
		case ESektorCCameraState::Hacked:
			CamCol = FLinearColor(0.15f, 0.90f, 0.98f, 0.96f); // Cyan
			break;
		case ESektorCCameraState::Normal:
		default:
			break;
		}

		FVector2D Fwd2D(Cam->GetActorForwardVector().X, Cam->GetActorForwardVector().Y);
		if (Fwd2D.SizeSquared() > KINDA_SMALL_NUMBER)
		{
			Fwd2D.Normalize();
			const float TickLen = bScanOverlay ? 13.f : 8.5f;
			const FVector2D Tip(
				FMath::Clamp(Pos.X + Fwd2D.X * TickLen, MapX + 2.f, MapX + MapSize - 2.f),
				FMath::Clamp(Pos.Y + Fwd2D.Y * TickLen, MapY + 2.f, MapY + MapSize - 2.f));
			Canvas->K2_DrawLine(Pos, Tip, bScanOverlay ? 2.0f : 1.5f, CamCol);

			if (bScanOverlay)
			{
				const float ConeRad = FMath::DegreesToRadians(FMath::Clamp(Cam->DetectionHalfAngleDeg, 12.f, 45.f));
				const float C = FMath::Cos(ConeRad);
				const float S = FMath::Sin(ConeRad);
				const FVector2D LeftDir(Fwd2D.X * C - Fwd2D.Y * S, Fwd2D.X * S + Fwd2D.Y * C);
				const FVector2D RightDir(Fwd2D.X * C + Fwd2D.Y * S, -Fwd2D.X * S + Fwd2D.Y * C);
				const FVector2D LTip(
					FMath::Clamp(Pos.X + LeftDir.X * 16.f, MapX + 2.f, MapX + MapSize - 2.f),
					FMath::Clamp(Pos.Y + LeftDir.Y * 16.f, MapY + 2.f, MapY + MapSize - 2.f));
				const FVector2D RTip(
					FMath::Clamp(Pos.X + RightDir.X * 16.f, MapX + 2.f, MapX + MapSize - 2.f),
					FMath::Clamp(Pos.Y + RightDir.Y * 16.f, MapY + 2.f, MapY + MapSize - 2.f));
				FLinearColor ConeCol = CamCol;
				ConeCol.A = 0.24f;
				DrawFilledTriangle(Canvas, Pos, LTip, RTip, ConeCol);
			}
		}

		const float DotSize = bScanOverlay ? 6.f : 5.f;
		DrawRect(FLinearColor(0.02f, 0.02f, 0.03f, 0.9f), Pos.X - DotSize * 0.5f - 1.f, Pos.Y - DotSize * 0.5f - 1.f, DotSize + 2.f, DotSize + 2.f);
		DrawRect(CamCol, Pos.X - DotSize * 0.5f, Pos.Y - DotSize * 0.5f, DotSize, DotSize);
	}

	// 4) Informants & Blockwarte (exposed = red/orange diamond; reporting = blinking red; unexposed in scan = subtle gray dot)
	if (bStoryMarkers) // GE65
	for (TActorIterator<ASektorCInformantNPC> It(World); It; ++It)
	{
		ASektorCInformantNPC* NPC = *It;
		if (!IsValid(NPC))
		{
			continue;
		}
		FVector2D Pos;
		if (!WorldToMinimap(NPC->GetActorLocation(), Pos, false))
		{
			continue;
		}

		const bool bReporting = IsInformantActivelyReporting(NPC);
		const bool bExposed = NPC->IsExposed();

		if (bReporting)
		{
			const float Blink = 0.5f + 0.5f * FMath::Sin(TimeSec * 14.f);
			const FLinearColor AlertRed(1.0f, 0.14f, 0.12f, 0.65f + 0.35f * Blink);
			DrawFilledDiamond(Canvas, Pos, 6.5f, FLinearColor(0.02f, 0.02f, 0.03f, 0.92f));
			DrawFilledDiamond(Canvas, Pos, 5.2f, AlertRed);
			const float PulseR = FMath::Lerp(6.f, 11.f, Blink);
			DrawCircleOutline(Canvas, Pos, PulseR, 10, 1.5f, FLinearColor(1.0f, 0.16f, 0.14f, 0.85f * (1.f - Blink * 0.5f)));
		}
		else if (bExposed && NPC->IsHostileRole())
		{
			const bool bBlockwart = (NPC->InformantRole == ESektorCInformantRole::Blockwart);
			const FLinearColor HostileCol = bBlockwart
				? FLinearColor(0.98f, 0.45f, 0.12f, 0.98f)   // Blockwart = Orange-Red
				: FLinearColor(0.96f, 0.18f, 0.18f, 0.98f);  // Spitzel = Crimson Red
			DrawFilledDiamond(Canvas, Pos, 5.8f, FLinearColor(0.02f, 0.02f, 0.03f, 0.90f));
			DrawFilledDiamond(Canvas, Pos, 4.5f, HostileCol);
		}
		else if (bScanOverlay)
		{
			// Unexposed NPC during Shadow Protocol Scan: subtle gray-white dot
			DrawRect(FLinearColor(0.02f, 0.02f, 0.03f, 0.75f), Pos.X - 2.5f, Pos.Y - 2.5f, 5.f, 5.f);
			DrawRect(FLinearColor(0.76f, 0.79f, 0.84f, 0.82f), Pos.X - 1.8f, Pos.Y - 1.8f, 3.6f, 3.6f);
		}
	}

	// 5) Own Vehicle (BP_Auto_Salzstrasse37) when player is on foot — clamped to minimap edge if far away!
	if (!bInVehicle)
	{
		for (TActorIterator<AWheeledVehiclePawn> It(World); It; ++It)
		{
			AWheeledVehiclePawn* Veh = *It;
			if (!IsValid(Veh) || Veh == PlayerPawn)
			{
				continue;
			}
			FVector2D Pos;
			if (WorldToMinimap(Veh->GetActorLocation(), Pos, true))
			{
				// Crisp light-blue vehicle badge
				const float CarW = 9.f;
				const float CarH = 6.f;
				DrawRect(FLinearColor(0.02f, 0.04f, 0.06f, 0.94f), Pos.X - CarW * 0.5f - 1.5f, Pos.Y - CarH * 0.5f - 1.5f, CarW + 3.f, CarH + 3.f);
				DrawRect(FLinearColor(0.30f, 0.78f, 1.0f, 0.98f), Pos.X - CarW * 0.5f, Pos.Y - CarH * 0.5f, CarW, CarH);
				DrawRect(FLinearColor(0.84f, 0.95f, 1.0f, 0.95f), Pos.X - 2.5f, Pos.Y - 1.5f, 5.f, 2.2f);
			}
		}
	}

	// 5b) Active mission objective (gold/red diamond, same world->minimap projection as the player)
	if (USektorCMissionSubsystem* Mission = World->GetSubsystem<USektorCMissionSubsystem>())
	{
		if (Mission->HasCurrentObjective())
		{
			FVector2D Pos;
			if (WorldToMinimap(Mission->GetCurrentObjectiveWorldLocation(), Pos, true))
			{
				const float Pulse = 0.55f + 0.45f * FMath::Sin(TimeSec * 5.2f);
				DrawFilledDiamond(Canvas, Pos, 7.2f, FLinearColor(0.03f, 0.03f, 0.04f, 0.92f));
				DrawFilledDiamond(Canvas, Pos, 5.4f, FLinearColor(0.96f, 0.28f + 0.42f * Pulse, 0.16f, 0.98f));
			}
		}
	}

	// 6) Player Directional Arrow (dead center, oriented along camera/control heading)
	{
		FRotator HeadingRot = PC->GetControlRotation();
		if (PC->PlayerCameraManager)
		{
			HeadingRot = PC->PlayerCameraManager->GetCameraRotation();
		}
		FVector2D Fwd(HeadingRot.Vector().X, HeadingRot.Vector().Y);
		if (Fwd.SizeSquared() < KINDA_SMALL_NUMBER)
		{
			Fwd = FVector2D(PlayerPawn->GetActorForwardVector().X, PlayerPawn->GetActorForwardVector().Y);
		}
		if (!Fwd.Normalize())
		{
			Fwd = FVector2D(0.f, -1.f); // North default
		}
		const FVector2D Right(-Fwd.Y, Fwd.X);
		const FVector2D Center(MapCenterX, MapCenterY);

		// Subtle dark backing chevron for crisp contrast
		const FVector2D BackTip = Center + Fwd * 10.5f;
		const FVector2D BackLeft = Center - Fwd * 7.5f - Right * 7.5f;
		const FVector2D BackRight = Center - Fwd * 7.5f + Right * 7.5f;
		const FVector2D BackNotch = Center - Fwd * 3.0f;
		DrawFilledTriangle(Canvas, BackTip, BackLeft, BackNotch, FLinearColor(0.02f, 0.02f, 0.03f, 0.92f));
		DrawFilledTriangle(Canvas, BackTip, BackNotch, BackRight, FLinearColor(0.02f, 0.02f, 0.03f, 0.92f));

		// Bright white-gold chevron
		const FVector2D Tip = Center + Fwd * 8.5f;
		const FVector2D Left = Center - Fwd * 5.8f - Right * 5.8f;
		const FVector2D RightPt = Center - Fwd * 5.8f + Right * 5.8f;
		const FVector2D Notch = Center - Fwd * 2.2f;
		DrawFilledTriangle(Canvas, Tip, Left, Notch, FLinearColor(0.98f, 0.93f, 0.72f, 1.0f));
		DrawFilledTriangle(Canvas, Tip, Notch, RightPt, FLinearColor(0.92f, 0.76f, 0.34f, 1.0f));
	}

	// 7) Crisp 2 px Noir Border (turns amber / pulsing red at high Kaestner suspicion!)
	FLinearColor BorderCol = bScanOverlay
		? FLinearColor(0.14f, 0.86f, 0.96f, 0.92f)
		: FLinearColor(0.42f, 0.47f, 0.55f, 0.88f);
	if (Susp >= 70.f)
	{
		const float Pulse = 0.65f + 0.35f * FMath::Sin(TimeSec * 8.f);
		BorderCol = FLinearColor(0.96f, 0.16f, 0.14f, Pulse);
	}
	else if (Susp >= 45.f)
	{
		BorderCol = FLinearColor(0.96f, 0.54f, 0.14f, 0.95f);
	}
	else if (Susp >= 25.f)
	{
		BorderCol = FLinearColor(0.88f, 0.72f, 0.22f, 0.90f);
	}

	DrawRect(BorderCol, MapX - Border, MapY - Border, MapSize + Border * 2.f, Border);                  // Top
	DrawRect(BorderCol, MapX - Border, MapY + MapSize, MapSize + Border * 2.f, Border);                 // Bottom
	DrawRect(BorderCol, MapX - Border, MapY, Border, MapSize);                                          // Left
	DrawRect(BorderCol, MapX + MapSize, MapY, Border, MapSize);                                         // Right

	// 8) North Compass Badge "N" at top edge of minimap
	{
		const float BadgeW = 20.f;
		const float BadgeH = 16.f;
		const float BadgeX = MapCenterX - BadgeW * 0.5f;
		const float BadgeY = MapY - BadgeH * 0.5f - 1.f;
		DrawRect(FLinearColor(0.04f, 0.05f, 0.07f, 0.96f), BadgeX, BadgeY, BadgeW, BadgeH);
		DrawRect(BorderCol, BadgeX, BadgeY, BadgeW, 1.5f);
		float NW = 0.f, NH = 0.f;
		GetTextSize(TEXT("N"), NW, NH, SmallFont, 0.88f);
		DrawText(TEXT("N"), FLinearColor(0.96f, 0.82f, 0.36f, 1.0f),
			BadgeX + (BadgeW - NW) * 0.5f, BadgeY + (BadgeH - NH) * 0.5f - 0.5f, SmallFont, 0.88f, false);
	}

	// 9) Footer bar: "SCHLOSSBERG · CHEMNITZ" on foot, or live speedometer "XX km/h" in vehicle
	{
		const float FootY = MapY + MapSize + Border;
		DrawRect(FLinearColor(0.03f, 0.035f, 0.05f, 0.92f), MapX - Border, FootY, MapSize + Border * 2.f, FooterH);

		if (bInVehicle)
		{
			const TCHAR* RegionShort = TEXT("SCHLOSSBERG");
			if (PlayerLoc.Y < -1785000.f) { RegionShort = TEXT("LEIPZIG-S\u00DCD"); }
			else if (PlayerLoc.X < -780000.f && PlayerLoc.Y > 40000.f) { RegionShort = TEXT("SACHSENRING"); }
			else if (PlayerLoc.X >= -360000.f && PlayerLoc.X <= -285000.f && PlayerLoc.Y >= -285000.f && PlayerLoc.Y <= -205000.f) { RegionShort = TEXT("CHEMNITZ CENTER"); }
			else if (PlayerLoc.Y < -255000.f && PlayerLoc.Y >= -1785000.f) { RegionShort = TEXT("AUTOBAHN A72"); }
			else if (PlayerLoc.X < -540000.f && PlayerLoc.Y <= 40000.f) { RegionShort = TEXT("AUTOBAHN A4"); }
			else if (PlayerLoc.X < -200000.f) { RegionShort = TEXT("CHEMNITZ-WEST"); }
			DrawText(RegionShort, FLinearColor(0.70f, 0.73f, 0.78f, 0.92f), MapX + 6.f, FootY + 5.f, SmallFont, 0.82f, false);

			const FString SpeedStr = FString::Printf(TEXT("%d km/h"), FMath::RoundToInt(SpeedKmh));
			float SW = 0.f, SH = 0.f;
			GetTextSize(SpeedStr, SW, SH, SmallFont, 0.95f);
			const FLinearColor SpeedCol = (SpeedKmh >= 55.f)
				? FLinearColor(0.98f, 0.74f, 0.22f, 1.0f)
				: FLinearColor(0.95f, 0.95f, 0.92f, 0.98f);
			DrawText(SpeedStr, SpeedCol, MapX + MapSize - SW - 6.f, FootY + 4.f, SmallFont, 0.95f, false);
		}
		else
		{
			const TCHAR* RegionLong = TEXT("CHEMNITZ \u00B7 SCHLOSSBERG");
			if (PlayerLoc.Y < -1785000.f) { RegionLong = TEXT("LEIPZIG-S\u00DCD"); }
			else if (PlayerLoc.X < -780000.f && PlayerLoc.Y > 40000.f) { RegionLong = TEXT("SACHSENRING"); }
			else if (PlayerLoc.X >= -360000.f && PlayerLoc.X <= -285000.f && PlayerLoc.Y >= -285000.f && PlayerLoc.Y <= -205000.f) { RegionLong = TEXT("CHEMNITZ CENTER"); }
			else if (PlayerLoc.Y < -255000.f && PlayerLoc.Y >= -1785000.f) { RegionLong = TEXT("AUTOBAHN A72"); }
			else if (PlayerLoc.X < -540000.f && PlayerLoc.Y <= 40000.f) { RegionLong = TEXT("AUTOBAHN A4"); }
			else if (PlayerLoc.X < -200000.f) { RegionLong = TEXT("CHEMNITZ-WEST"); }
			DrawText(RegionLong, FLinearColor(0.76f, 0.79f, 0.84f, 0.94f), MapX + 6.f, FootY + 5.f, SmallFont, 0.82f, false);

			const FString ScaleStr = FString::Printf(TEXT("%dm"), FMath::RoundToInt(RadiusCm / 100.f));
			float SW = 0.f, SH = 0.f;
			GetTextSize(ScaleStr, SW, SH, SmallFont, 0.80f);
			DrawText(ScaleStr, FLinearColor(0.55f, 0.59f, 0.66f, 0.88f), MapX + MapSize - SW - 6.f, FootY + 5.f, SmallFont, 0.80f, false);
		}
	}

	// 10) Noir clock & date bar: same width as the minimap frame, 6 px above it
	{
		const float BarH = 30.f;
		const float FrameX = MapX - 4.f;
		const float FrameTop = MapY - 4.f;
		DrawClockBar(FrameX, FrameTop - 6.f - BarH, MapSize + 8.f, BarH, BorderCol, Font, SmallFont);
	}
}

ASektorCDayNightManager* ASektorCHUD::GetDayNightManager()
{
	if (ASektorCDayNightManager* Mgr = CachedDayNightManager.Get())
	{
		return Mgr;
	}
	UWorld* World = GetWorld();
	if (!World || World->GetTimeSeconds() < NextDayNightLookupTime)
	{
		return nullptr;
	}
	NextDayNightLookupTime = World->GetTimeSeconds() + 1.0f;
	for (TActorIterator<ASektorCDayNightManager> It(World); It; ++It)
	{
		CachedDayNightManager = *It;
		return *It;
	}
	return nullptr;
}

void ASektorCHUD::DrawClockBar(float X, float Y, float BarW, float BarH, const FLinearColor& FrameCol, UFont* Font, UFont* SmallFont)
{
	ASektorCDayNightManager* Mgr = GetDayNightManager();
	if (!Mgr || !Font || !SmallFont)
	{
		return;
	}

	// Background rgba(10,12,16,0.84) + fine 1 px frame in minimap border colour
	DrawRect(FLinearColor(10.f / 255.f, 12.f / 255.f, 16.f / 255.f, 0.84f), X, Y, BarW, BarH);
	const FLinearColor Frame(FrameCol.R, FrameCol.G, FrameCol.B, FrameCol.A * 0.85f);
	DrawRect(Frame, X, Y, BarW, 1.f);
	DrawRect(Frame, X, Y + BarH - 1.f, BarW, 1.f);
	DrawRect(Frame, X, Y, 1.f, BarH);
	DrawRect(Frame, X + BarW - 1.f, Y, 1.f, BarH);

	const float Pad = 8.f;
	float CursorX = X + Pad;

	// Left: HH:MM in warm ivory
	const FString TimeStr = Mgr->GetFormattedTimeString();
	float TimeScale = 1.0f;
	float TW = 0.f, TH = 0.f;
	GetTextSize(TimeStr, TW, TH, Font, TimeScale);
	if (TH > BarH - 4.f && TH > 0.f)
	{
		TimeScale *= (BarH - 4.f) / TH;
		GetTextSize(TimeStr, TW, TH, Font, TimeScale);
	}
	DrawText(TimeStr, FLinearColor(0.98f, 0.95f, 0.86f, 1.0f), CursorX, Y + (BarH - TH) * 0.5f, Font, TimeScale, false);
	CursorX += TW + 7.f;

	// Day/night dot: warm gold by day, cool silver-blue at night
	const bool bNight = Mgr->IsNightTime();
	const FLinearColor DotCol = bNight ? FLinearColor(0.66f, 0.78f, 0.95f, 0.95f) : FLinearColor(0.98f, 0.78f, 0.30f, 1.0f);
	const float Dot = 6.f;
	DrawRect(DotCol, CursorX, Y + (BarH - Dot) * 0.5f, Dot, Dot);
	CursorX += Dot + 6.f;

	// Amber time-lapse badge (30x / 120x)
	const float Speed = Mgr->GetTimeScaleMultiplier();
	if (Speed > 1.01f)
	{
		const FString Badge = FString::Printf(TEXT("%d×"), FMath::RoundToInt(Speed));
		float BW = 0.f, BH = 0.f;
		GetTextSize(Badge, BW, BH, SmallFont, 0.80f);
		const float BoxW = BW + 8.f;
		const float BoxH = FMath::Min(BarH - 10.f, BH + 4.f);
		const float BoxY = Y + (BarH - BoxH) * 0.5f;
		DrawRect(FLinearColor(0.96f, 0.62f, 0.14f, 0.92f), CursorX, BoxY, BoxW, BoxH);
		DrawText(Badge, FLinearColor(0.06f, 0.05f, 0.04f, 1.0f), CursorX + 4.f, BoxY + (BoxH - BH) * 0.5f, SmallFont, 0.80f, false);
		CursorX += BoxW + 6.f;
	}

	// Right: German date in cool light grey, right-aligned; shrinks to fit available space
	const FString DateStr = Mgr->GetFormattedDateString();
	float DateScale = 0.92f;
	float DW = 0.f, DH = 0.f;
	GetTextSize(DateStr, DW, DH, SmallFont, DateScale);
	const float Avail = (X + BarW - Pad) - CursorX;
	if (DW > Avail && DW > 0.f)
	{
		DateScale *= FMath::Max(0.6f, Avail / DW);
		GetTextSize(DateStr, DW, DH, SmallFont, DateScale);
	}
	DrawText(DateStr, FLinearColor(0.78f, 0.81f, 0.86f, 0.96f), X + BarW - Pad - DW, Y + (BarH - DH) * 0.5f, SmallFont, DateScale, false);
}

void ASektorCHUD::DrawVehicleSpeedometer(UFont* LargeFont, UFont* Font, UFont* SmallFont, bool bStoryOn)
{
	if (!Canvas || !LargeFont || !Font || !SmallFont)
	{
		return;
	}

	APlayerController* PC = GetOwningPlayerController();
	AWheeledVehiclePawn* Vehicle = PC ? Cast<AWheeledVehiclePawn>(PC->GetPawn()) : nullptr;
	if (!Vehicle)
	{
		DisplayedSpeedKmh = 0.f;
		return;
	}

	UWorld* World = GetWorld();
	const float DeltaTime = World ? FMath::Clamp(World->GetDeltaSeconds(), 0.001f, 0.1f) : 0.016f;

	// True ground speed in km/h (cm/s * 0.036) with smooth damping so digits never jitter
	const float RawSpeedKmh = Vehicle->GetVelocity().Size2D() * 0.036f;
	DisplayedSpeedKmh = FMath::FInterpTo(DisplayedSpeedKmh, RawSpeedKmh, DeltaTime, 12.f);
	if (RawSpeedKmh < 0.35f && DisplayedSpeedKmh < 0.5f)
	{
		DisplayedSpeedKmh = 0.f;
	}
	const int32 SpeedInt = FMath::Max(0, FMath::RoundToInt(DisplayedSpeedKmh));

	// Determine Tesla-style gear indicator (P / R / N / D)
	int32 ActiveGearIdx = 0; // 0=P, 1=R, 2=N, 3=D
	if (UChaosWheeledVehicleMovementComponent* MoveComp = Cast<UChaosWheeledVehicleMovementComponent>(Vehicle->GetVehicleMovementComponent()))
	{
		const int32 Gear = MoveComp->GetCurrentGear();
		if (Gear < 0)
		{
			ActiveGearIdx = 1; // R
		}
		else if (Gear > 0 || SpeedInt >= 2 || MoveComp->GetThrottleInput() > 0.05f)
		{
			ActiveGearIdx = 3; // D
		}
		else if (SpeedInt >= 1)
		{
			ActiveGearIdx = 2; // N
		}
		else
		{
			ActiveGearIdx = 0; // P
		}
	}
	else if (SpeedInt >= 1)
	{
		ActiveGearIdx = 3;
	}

	// Minimalist Tesla-style card in top-right corner
	const float W = Canvas->SizeX;
	const float Margin = 24.f;
	const float CardW = 168.f;
	const float CardH = 116.f;
	const float X = W - CardW - Margin;
	const float Y = bStoryOn ? 132.f : 24.f;

	// Frosted dark-glass card + crisp hairline frame
	const FLinearColor CardBg(0.042f, 0.048f, 0.060f, 0.80f);
	const FLinearColor BorderCol(0.88f, 0.91f, 0.96f, 0.18f);
	DrawRect(CardBg, X, Y, CardW, CardH);
	DrawRect(BorderCol, X, Y, CardW, 1.f);
	DrawRect(BorderCol, X, Y + CardH - 1.f, CardW, 1.f);
	DrawRect(BorderCol, X, Y, 1.f, CardH);
	DrawRect(BorderCol, X + CardW - 1.f, Y, 1.f, CardH);

	// Subtle Tesla top power/speed bar (2.5 px)
	const float SpeedFrac = FMath::Clamp(DisplayedSpeedKmh / 160.f, 0.f, 1.f);
	const FLinearColor AccentCol = (DisplayedSpeedKmh >= 95.f)
		? FLinearColor(0.23f, 0.62f, 1.00f, 0.96f)
		: FLinearColor(0.90f, 0.93f, 0.97f, 0.86f);
	DrawRect(FLinearColor(0.16f, 0.18f, 0.22f, 0.60f), X + 1.f, Y + 1.f, CardW - 2.f, 2.5f);
	if (SpeedFrac > 0.005f)
	{
		DrawRect(AccentCol, X + 1.f, Y + 1.f, (CardW - 2.f) * SpeedFrac, 2.5f);
	}

	// Large crisp sans-serif speed digits
	const FString SpeedStr = FString::Printf(TEXT("%d"), SpeedInt);
	const float NumScale = 2.85f;
	float NumW = 0.f, NumH = 0.f;
	GetTextSize(SpeedStr, NumW, NumH, LargeFont, NumScale);
	const float NumX = X + (CardW - NumW) * 0.5f;
	const float NumY = Y + 12.f;

	// Subtle drop shadow + pure Tesla white digits
	DrawText(SpeedStr, FLinearColor(0.0f, 0.0f, 0.0f, 0.45f), NumX + 1.5f, NumY + 1.5f, LargeFont, NumScale, false);
	DrawText(SpeedStr, FLinearColor(0.97f, 0.98f, 1.00f, 1.00f), NumX, NumY, LargeFont, NumScale, false);

	// Subtle 'km/h' label underneath
	const FString UnitStr = TEXT("km/h");
	const float UnitScale = 0.95f;
	float UnitW = 0.f, UnitH = 0.f;
	GetTextSize(UnitStr, UnitW, UnitH, SmallFont, UnitScale);
	const float UnitX = X + (CardW - UnitW) * 0.5f;
	const float UnitY = Y + 65.f;
	DrawText(UnitStr, FLinearColor(0.68f, 0.72f, 0.79f, 0.92f), UnitX, UnitY, SmallFont, UnitScale, false);

	// Subtle hairline divider above PRND bar
	const float DivY = Y + 86.f;
	DrawRect(FLinearColor(0.86f, 0.90f, 0.96f, 0.12f), X + 16.f, DivY, CardW - 32.f, 1.f);

	// Tesla-style P R N D gear strip
	static const TCHAR* GearLabels[4] = { TEXT("P"), TEXT("R"), TEXT("N"), TEXT("D") };
	const float StripPadX = 24.f;
	const float StepX = (CardW - StripPadX * 2.f) / 3.f;
	const float GearY = Y + 92.f;
	for (int32 i = 0; i < 4; ++i)
	{
		const bool bActive = (i == ActiveGearIdx);
		const FString GStr(GearLabels[i]);
		const float GScale = bActive ? 1.05f : 0.90f;
		float GW = 0.f, GH = 0.f;
		GetTextSize(GStr, GW, GH, Font, GScale);
		const float GX = X + StripPadX + StepX * static_cast<float>(i) - GW * 0.5f;
		const FLinearColor GCol = bActive
			? FLinearColor(0.98f, 0.99f, 1.00f, 1.00f)
			: FLinearColor(0.55f, 0.59f, 0.66f, 0.36f);
		DrawText(GStr, GCol, GX, GearY, Font, GScale, false);
		if (bActive)
		{
			DrawRect(AccentCol, GX - 2.f, GearY + GH + 1.f, GW + 4.f, 2.f);
		}
	}
}

void ASektorCHUD::DrawMissionPanel(UFont* Font, UFont* SmallFont, bool bStoryOn)
{
	if (!Canvas || !Font || !SmallFont)
	{
		return;
	}

	UWorld* World = GetWorld();
	APlayerController* PC = GetOwningPlayerController();
	if (!World || !PC)
	{
		return;
	}

	USektorCMissionSubsystem* Mission = World->GetSubsystem<USektorCMissionSubsystem>();
	if (!Mission)
	{
		return;
	}

	const bool bHasMission = Mission->HasActiveMission() || Mission->GetActiveMission().bCompleted;
	if (!bHasMission && !Mission->HasHudToast())
	{
		return;
	}

	const FSektorCMission Active = Mission->GetActiveMission();
	const FSektorCSectorProgress Sector = Mission->GetSectorProgress(Active.SectorName.IsNone() ? FName(TEXT("Schloßberg")) : Active.SectorName);
	const FSektorCMissionObjective Objective = Mission->GetCurrentObjective();

	const float X = 24.f;
	const float Y = bStoryOn ? 132.f : 24.f;
	const float BoxW = 352.f;
	const float BoxH = Active.bCompleted ? 86.f : 124.f;

	const FLinearColor PanelBg(0.045f, 0.046f, 0.050f, 0.78f);
	const FLinearColor AccentRed(0.78f, 0.16f, 0.14f, 0.95f);
	const FLinearColor AccentGold(0.90f, 0.72f, 0.28f, 0.96f);
	const FLinearColor TextLight(0.95f, 0.94f, 0.90f, 0.98f);
	const FLinearColor TextMuted(0.72f, 0.73f, 0.76f, 0.92f);

	DrawRect(PanelBg, X, Y, BoxW, BoxH);
	DrawRect(AccentRed, X, Y, 3.f, BoxH);
	DrawRect(AccentGold, X, Y, BoxW, 2.f);

	FString SectorLabel = Sector.SectorName.ToString().ToUpper();
	if (Sector.SectorName == FName(TEXT("Schloßberg")) || SectorLabel.Contains(TEXT("SCHLOSSBERG")) || SectorLabel.Contains(TEXT("SCHLOßBERG")))
	{
		SectorLabel = TEXT("SCHLOSSBERG");
	}
	const FString SectorLine = FString::Printf(TEXT("%s  ·  %.0f%%"), *SectorLabel, Sector.ControlPercent);
	DrawText(SectorLine, AccentGold, X + 14.f, Y + 10.f, SmallFont, 0.92f, false);

	const float BarX = X + 14.f;
	const float BarY = Y + 30.f;
	const float BarW = BoxW - 28.f;
	DrawRect(FLinearColor(0.12f, 0.12f, 0.14f, 0.90f), BarX, BarY, BarW, 8.f);
	DrawRect(AccentRed, BarX, BarY, BarW * FMath::Clamp(Sector.ControlPercent / 100.f, 0.f, 1.f), 8.f);

	DrawText(Active.Title.ToString(), TextLight, X + 14.f, Y + 44.f, Font, 0.92f, false);

	if (Active.bCompleted)
	{
		DrawText(TEXT("Sektor gesichert"), TextMuted, X + 14.f, Y + 66.f, SmallFont, 0.90f, false);
	}
	else if (Mission->HasCurrentObjective())
	{
		DrawText(Objective.Title.ToString(), TextMuted, X + 14.f, Y + 66.f, SmallFont, 0.92f, false);

		float DistM = 0.f;
		if (APawn* Pawn = PC->GetPawn())
		{
			DistM = FVector::Dist(Pawn->GetActorLocation(), Mission->GetCurrentObjectiveWorldLocation()) / 100.f;
		}
		const FString DistLine = FString::Printf(TEXT("%.0f m"), DistM);
		DrawText(DistLine, AccentGold, X + 14.f, Y + 88.f, Font, 0.95f, false);
	}

	if (Mission->HasHudToast())
	{
		const FString Toast = Mission->GetHudToastMessage();
		float TW = 0.f, TH = 0.f;
		GetTextSize(Toast, TW, TH, Font, 0.95f);
		const float BW = TW + 32.f;
		const float BH = TH + 16.f;
		const float BX = (Canvas->SizeX - BW) * 0.5f;
		const float BY = bStoryOn ? 132.f : 28.f;
		DrawRect(FLinearColor(0.04f, 0.04f, 0.05f, 0.86f), BX, BY, BW, BH);
		DrawRect(AccentGold, BX, BY, BW, 2.f);
		DrawText(Toast, TextLight, BX + 16.f, BY + 8.f, Font, 0.95f, false);
	}
}

void ASektorCHUD::DrawTeleportHint(UFont* Font)
{
	if (!Canvas || !Font)
	{
		return;
	}

	ASektorCPlayerController* PC = Cast<ASektorCPlayerController>(GetOwningPlayerController());
	if (PC && PC->IsTeleportMenuOpen())
	{
		return;
	}

	const FString Hint = TEXT("[M] Teleport");
	const float TextScale = 0.98f;
	float TextW = 0.f;
	float TextH = 0.f;
	GetTextSize(Hint, TextW, TextH, Font, TextScale);

	const float PadX = 12.f;
	const float PadY = 6.f;
	const float BoxW = TextW + PadX * 2.f;
	const float BoxH = TextH + PadY * 2.f;
	// Linke Bildmitte: frei von Missions-Panel, Tacho, Uhr, Minimap und den unteren Hinweisleisten.
	const float BoxX = 24.f;
	const float BoxY = Canvas->SizeY * 0.46f;

	DrawRect(FLinearColor(0.03f, 0.035f, 0.05f, 0.62f), BoxX, BoxY, BoxW, BoxH);
	DrawRect(FLinearColor(0.78f, 0.80f, 0.86f, 0.55f), BoxX, BoxY, BoxW, 1.5f);
	DrawText(Hint, FLinearColor(0.92f, 0.93f, 0.95f, 0.94f), BoxX + PadX, BoxY + PadY, Font, TextScale, false);
}

void ASektorCHUD::DrawInteractionPrompt(UFont* Font, UFont* SmallFont)
{
	if (!Canvas || !Font)
	{
		return;
	}
	(void)SmallFont;

	ASektorCPlayerController* PC = Cast<ASektorCPlayerController>(GetOwningPlayerController());
	if (!PC || !PC->HasActiveInteractPrompt())
	{
		return;
	}

	const FString Hint = PC->GetActiveInteractPromptText().ToString();
	if (Hint.IsEmpty())
	{
		return;
	}

	const float TextScale = 1.12f;
	float TextW = 0.f;
	float TextH = 0.f;
	GetTextSize(Hint, TextW, TextH, Font, TextScale);

	const float PadX = 20.f;
	const float PadY = 9.f;
	const float BoxW = TextW + PadX * 2.f;
	const float BoxH = TextH + PadY * 2.f;
	const float BoxX = (Canvas->SizeX - BoxW) * 0.5f;
	float BoxY = Canvas->SizeY * 0.78f;

	if (UWorld* World = GetWorld())
	{
		if (USektorCSurveillanceSubsystem* Sub = World->GetSubsystem<USektorCSurveillanceSubsystem>())
		{
			if (Sub->IsDirectionalMicActive())
			{
				BoxY = Canvas->SizeY * 0.66f;
			}
		}
	}

	DrawRect(FLinearColor(0.04f, 0.04f, 0.045f, 0.76f), BoxX, BoxY, BoxW, BoxH);
	DrawRect(FLinearColor(0.90f, 0.72f, 0.28f, 0.92f), BoxX, BoxY, BoxW, 2.f);
	DrawText(Hint, FLinearColor(0.96f, 0.95f, 0.92f, 0.98f), BoxX + PadX, BoxY + PadY, Font, TextScale, false);
}
