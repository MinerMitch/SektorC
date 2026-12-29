#pragma once

#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"

class ASektorCPlayerController;

/** Eigenstaendiges Slate-Overlay fuer das Ingame-Teleportmenue (ohne Blueprint). */
class SSektorCTeleportMenu : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SSektorCTeleportMenu) {}
		SLATE_ARGUMENT(TWeakObjectPtr<ASektorCPlayerController>, OwnerController)
	SLATE_END_ARGS()

	void Construct(const FArguments& InArgs);

private:
	TSharedRef<SWidget> MakeDestinationButton(int32 DestinationIndex, const FText& Title, const FText& Subtitle);
	FReply HandleDestinationClicked(int32 DestinationIndex);
	FReply HandleCloseClicked();
	void HandleDestinationHovered(int32 DestinationIndex);
	void HandleDestinationUnhovered(int32 DestinationIndex);
	FSlateColor GetDestinationBorderColor(int32 DestinationIndex) const;
	FSlateColor GetDestinationFillColor(int32 DestinationIndex) const;

	TWeakObjectPtr<ASektorCPlayerController> OwnerController;
	int32 HoveredIndex = INDEX_NONE;
	bool bCloseHovered = false;
};
