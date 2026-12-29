#include "SektorCGameMode.h"
#include "SektorCHUD.h"
#include "SektorCPlayerController.h"
#include "UObject/ConstructorHelpers.h"

ASektorCGameMode::ASektorCGameMode()
{
	PlayerControllerClass = ASektorCPlayerController::StaticClass();
	HUDClass = ASektorCHUD::StaticClass();

	static ConstructorHelpers::FClassFinder<APawn> PlayerPawnBPClass(TEXT("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"));
	if (PlayerPawnBPClass.Class != nullptr)
	{
		DefaultPawnClass = PlayerPawnBPClass.Class;
	}
}
