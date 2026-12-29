#include "SektorCFalseTrail.h"

#include "Components/SceneComponent.h"
#include "Components/StaticMeshComponent.h"
#include "DrawDebugHelpers.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "SektorCInformantNPC.h"
#include "UObject/ConstructorHelpers.h"

#include "HAL/IConsoleManager.h"
// GE65: story missions (Camila/Kaestner) switch -> console var sc.StoryMissions (0=aus, 1=an)
static bool SC_StoryOn_SektorCFalseTrail()
{
	static IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("sc.StoryMissions"));
	return V && V->GetInt() != 0;
}


ASektorCFalseTrail::ASektorCFalseTrail()
{
	PrimaryActorTick.bCanEverTick = true;

	RootComp = CreateDefaultSubobject<USceneComponent>(TEXT("RootComp"));
	SetRootComponent(RootComp);

	static ConstructorHelpers::FObjectFinder<UStaticMesh> CubeMesh(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> SphereMesh(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> BasicMat(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));

	TransponderBoxMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("TransponderBoxMesh"));
	TransponderBoxMesh->SetupAttachment(RootComp);
	if (CubeMesh.Succeeded()) TransponderBoxMesh->SetStaticMesh(CubeMesh.Object);
	if (BasicMat.Succeeded()) TransponderBoxMesh->SetMaterial(0, BasicMat.Object);
	TransponderBoxMesh->SetRelativeLocation(FVector(0.f, 0.f, 8.f));
	TransponderBoxMesh->SetRelativeScale3D(FVector(0.28f, 0.20f, 0.14f));
	TransponderBoxMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	BeaconMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("BeaconMesh"));
	BeaconMesh->SetupAttachment(RootComp);
	if (SphereMesh.Succeeded()) BeaconMesh->SetStaticMesh(SphereMesh.Object);
	if (BasicMat.Succeeded()) BeaconMesh->SetMaterial(0, BasicMat.Object);
	BeaconMesh->SetRelativeLocation(FVector(0.f, 0.f, 24.f));
	BeaconMesh->SetRelativeScale3D(FVector(0.14f, 0.14f, 0.14f));
	BeaconMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ASektorCFalseTrail::BeginPlay()
{
	Super::BeginPlay();

	if (!SC_StoryOn_SektorCFalseTrail()) // GE65 Standby: Actor bleibt im Level, ist aber unsichtbar, ohne Kollision und ohne Tick
	{
		SetActorHiddenInGame(true);
		SetActorEnableCollision(false);
		SetActorTickEnabled(false);
		return;
	}

	if (TransponderBoxMesh)
	{
		if (UMaterialInstanceDynamic* Mat = TransponderBoxMesh->CreateAndSetMaterialInstanceDynamic(0))
		{
			Mat->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.14f, 0.15f, 0.17f, 1.f));
		}
	}
	if (BeaconMesh)
	{
		if (UMaterialInstanceDynamic* Mat = BeaconMesh->CreateAndSetMaterialInstanceDynamic(0))
		{
			Mat->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.18f, 0.90f, 0.98f, 1.f));
		}
	}
}

int32 ASektorCFalseTrail::TriggerLurePulse()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return 0;
	}

	int32 LuredCount = 0;
	const FVector MyLoc = GetActorLocation();

	for (TActorIterator<ASektorCInformantNPC> It(World); It; ++It)
	{
		ASektorCInformantNPC* NPC = *It;
		if (!NPC || !NPC->IsHostileRole())
		{
			continue;
		}

		if (FVector::Dist(MyLoc, NPC->GetActorLocation()) <= LureRadius)
		{
			if (NPC->LureToFalseTrail(MyLoc, FMath::Max(8.f, LifeTimeSeconds - ElapsedTime)))
			{
				LuredCount++;
			}
		}
	}

	return LuredCount;
}

void ASektorCFalseTrail::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	ElapsedTime += DeltaTime;
	if (ElapsedTime >= LifeTimeSeconds)
	{
		Destroy();
		return;
	}

	if (ElapsedTime >= NextPulseTime)
	{
		NextPulseTime += 3.5f;
		TriggerLurePulse();
	}

	// Pulsing visual decoy ring on the ground
	if (UWorld* World = GetWorld())
	{
		const float RingRadius = 40.f + FMath::Fmod(ElapsedTime * 160.f, 220.f);
		DrawDebugCircle(
			World,
			GetActorLocation() + FVector(0.f, 0.f, 12.f),
			RingRadius,
			24,
			FColor(45, 225, 255),
			false,
			-1.f,
			0,
			2.0f,
			FVector(1.f, 0.f, 0.f),
			FVector(0.f, 1.f, 0.f),
			false);
	}
}
