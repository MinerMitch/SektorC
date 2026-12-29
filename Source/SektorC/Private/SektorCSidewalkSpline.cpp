#include "SektorCSidewalkSpline.h"
#include "Components/SplineComponent.h"

ASektorCSidewalkSpline::ASektorCSidewalkSpline()
{
	PrimaryActorTick.bCanEverTick = false;

	SidewalkSpline = CreateDefaultSubobject<USplineComponent>(TEXT("SidewalkSpline"));
	SetRootComponent(SidewalkSpline);
	SidewalkSpline->SetClosedLoop(false);
	SidewalkSpline->SetMobility(EComponentMobility::Static);
}

float ASektorCSidewalkSpline::GetSplineLength() const
{
	return SidewalkSpline ? SidewalkSpline->GetSplineLength() : 0.0f;
}
