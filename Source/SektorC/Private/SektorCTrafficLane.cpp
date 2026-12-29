#include "SektorCTrafficLane.h"
#include "Components/SplineComponent.h"

ASektorCTrafficLane::ASektorCTrafficLane()
{
	PrimaryActorTick.bCanEverTick = false;

	LaneSpline = CreateDefaultSubobject<USplineComponent>(TEXT("LaneSpline"));
	SetRootComponent(LaneSpline);
	LaneSpline->SetClosedLoop(true);
	LaneSpline->SetMobility(EComponentMobility::Static);
}

float ASektorCTrafficLane::GetSplineLength() const
{
	return LaneSpline ? LaneSpline->GetSplineLength() : 0.0f;
}

void ASektorCTrafficLane::GetTransformAtDistance(float Distance, FVector& OutLocation, FRotator& OutRotation) const
{
	if (!LaneSpline)
	{
		OutLocation = GetActorLocation();
		OutRotation = GetActorRotation();
		return;
	}
	const float Len = FMath::Max(LaneSpline->GetSplineLength(), 1.0f);
	const float ClampedDist = LaneSpline->IsClosedLoop() ? FMath::Fmod(FMath::Fmod(Distance, Len) + Len, Len) : FMath::Clamp(Distance, 0.0f, Len);
	OutLocation = LaneSpline->GetLocationAtDistanceAlongSpline(ClampedDist, ESplineCoordinateSpace::World);
	OutRotation = LaneSpline->GetRotationAtDistanceAlongSpline(ClampedDist, ESplineCoordinateSpace::World);
}
