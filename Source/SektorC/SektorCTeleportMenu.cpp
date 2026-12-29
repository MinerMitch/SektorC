#include "SektorCTeleportMenu.h"

#include "SektorCPlayerController.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

#define LOCTEXT_NAMESPACE "SektorCTeleportMenu"

void SSektorCTeleportMenu::Construct(const FArguments& InArgs)
{
	OwnerController = InArgs._OwnerController;

	const FSlateFontInfo TitleFont = FCoreStyle::GetDefaultFontStyle("Bold", 24);
	const FSlateFontInfo SubtitleFont = FCoreStyle::GetDefaultFontStyle("Regular", 13);
	const FSlateFontInfo CloseFont = FCoreStyle::GetDefaultFontStyle("Bold", 15);

	struct FDestCopy
	{
		FText Title;
		FText Subtitle;
	};

	const FDestCopy Destinations[6] = {
		{ LOCTEXT("Dest0Title", "Autobahnkreuz (Kreuz Chemnitz)"), LOCTEXT("Dest0Sub", "Gerade Autobahnspur am Kreuz Chemnitz") },
		{ LOCTEXT("Dest1Title", "Chemnitz – Schlossberg (Salzstraße 37)"), LOCTEXT("Dest1Sub", "Salzstraße nahe dem Startpunkt") },
		{ LOCTEXT("Dest2Title", "Chemnitz – Nord-West (NWO)"), LOCTEXT("Dest2Sub", "Hauptstraße in Chemnitz Nord-West") },
		{ LOCTEXT("Dest3Title", "Chemnitz – West"), LOCTEXT("Dest3Sub", "Hauptstraße in Chemnitz-West") },
		{ LOCTEXT("Dest4Title", "Chemnitz – Süd"), LOCTEXT("Dest4Sub", "Hauptstraße in Chemnitz-Süd") },
		{ LOCTEXT("Dest5Title", "Leipzig – Süd (Völkerschlachtdenkmal)"), LOCTEXT("Dest5Sub", "Hauptstraße nahe dem Völkerschlachtdenkmal") },
	};

	TSharedRef<SVerticalBox> DestinationList = SNew(SVerticalBox);
	for (int32 Index = 0; Index < 6; ++Index)
	{
		DestinationList->AddSlot()
		.AutoHeight()
		.Padding(0.f, 0.f, 0.f, 6.f)
		[
			MakeDestinationButton(Index, Destinations[Index].Title, Destinations[Index].Subtitle)
		];
	}

	ChildSlot
	[
		SNew(SOverlay)
		+ SOverlay::Slot()
		.HAlign(HAlign_Fill)
		.VAlign(VAlign_Fill)
		[
			SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
			.BorderBackgroundColor(FLinearColor(0.01f, 0.012f, 0.02f, 0.55f))
			.Padding(0.f)
		]
		+ SOverlay::Slot()
		.HAlign(HAlign_Center)
		.VAlign(VAlign_Center)
		[
			SNew(SBox)
			.WidthOverride(640.f)
			[
				SNew(SBorder)
				.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
				.BorderBackgroundColor(FLinearColor(0.42f, 0.48f, 0.58f, 0.95f))
				.Padding(2.f)
				[
					SNew(SBorder)
					.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
					.BorderBackgroundColor(FLinearColor(0.05f, 0.06f, 0.09f, 0.90f))
					.Padding(FMargin(22.f, 16.f, 22.f, 14.f))
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot()
						.AutoHeight()
						.Padding(0.f, 0.f, 0.f, 4.f)
						[
							SNew(STextBlock)
							.Text(LOCTEXT("Title", "TELEPORT – SEKTOR C"))
							.Font(TitleFont)
							.ColorAndOpacity(FLinearColor(0.96f, 0.95f, 0.90f, 1.f))
							.Justification(ETextJustify::Center)
						]
						+ SVerticalBox::Slot()
						.AutoHeight()
						.Padding(0.f, 0.f, 0.f, 12.f)
						[
							SNew(STextBlock)
							.Text(LOCTEXT("Subtitle", "Reise inkl. Fahrzeug"))
							.Font(SubtitleFont)
							.ColorAndOpacity(FLinearColor(0.78f, 0.80f, 0.84f, 0.96f))
							.Justification(ETextJustify::Center)
						]
						+ SVerticalBox::Slot()
						.AutoHeight()
						[
							DestinationList
						]
						+ SVerticalBox::Slot()
						.AutoHeight()
						.Padding(0.f, 4.f, 0.f, 0.f)
						[
							SNew(SButton)
							.ButtonStyle(FCoreStyle::Get(), "NoBorder")
							.ContentPadding(0.f)
							.OnClicked(this, &SSektorCTeleportMenu::HandleCloseClicked)
							.OnHovered_Lambda([this]() { bCloseHovered = true; })
							.OnUnhovered_Lambda([this]() { bCloseHovered = false; })
							[
								SNew(SBorder)
								.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
								.BorderBackgroundColor_Lambda([this]()
								{
									return bCloseHovered
										? FSlateColor(FLinearColor(0.28f, 0.22f, 0.12f, 0.96f))
										: FSlateColor(FLinearColor(0.12f, 0.13f, 0.16f, 0.94f));
								})
								.Padding(FMargin(14.f, 8.f))
								.HAlign(HAlign_Center)
								[
									SNew(STextBlock)
									.Text(LOCTEXT("Close", "Schließen [M / Esc]"))
									.Font(CloseFont)
									.ColorAndOpacity(FLinearColor(0.96f, 0.90f, 0.72f, 1.f))
									.Justification(ETextJustify::Center)
								]
							]
						]
					]
				]
			]
		]
	];
}

TSharedRef<SWidget> SSektorCTeleportMenu::MakeDestinationButton(int32 DestinationIndex, const FText& Title, const FText& Subtitle)
{
	const FSlateFontInfo TitleFont = FCoreStyle::GetDefaultFontStyle("Bold", 16);
	const FSlateFontInfo SubFont = FCoreStyle::GetDefaultFontStyle("Regular", 11);

	return SNew(SButton)
		.ButtonStyle(FCoreStyle::Get(), "NoBorder")
		.ContentPadding(0.f)
		.OnClicked(this, &SSektorCTeleportMenu::HandleDestinationClicked, DestinationIndex)
		.OnHovered(this, &SSektorCTeleportMenu::HandleDestinationHovered, DestinationIndex)
		.OnUnhovered(this, &SSektorCTeleportMenu::HandleDestinationUnhovered, DestinationIndex)
		[
			SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
			.BorderBackgroundColor(this, &SSektorCTeleportMenu::GetDestinationBorderColor, DestinationIndex)
			.Padding(1.5f)
			[
				SNew(SBorder)
				.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
				.BorderBackgroundColor(this, &SSektorCTeleportMenu::GetDestinationFillColor, DestinationIndex)
				.Padding(FMargin(16.f, 8.f))
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot()
					.AutoHeight()
					[
						SNew(STextBlock)
						.Text(Title)
						.Font(TitleFont)
						.ColorAndOpacity(FLinearColor(0.97f, 0.96f, 0.92f, 1.f))
					]
					+ SVerticalBox::Slot()
					.AutoHeight()
					.Padding(0.f, 3.f, 0.f, 0.f)
					[
						SNew(STextBlock)
						.Text(Subtitle)
						.Font(SubFont)
						.ColorAndOpacity(FLinearColor(0.70f, 0.74f, 0.80f, 0.95f))
					]
				]
			]
		];
}

FReply SSektorCTeleportMenu::HandleDestinationClicked(int32 DestinationIndex)
{
	if (ASektorCPlayerController* PC = OwnerController.Get())
	{
		PC->TeleportToIndex(DestinationIndex);
	}
	return FReply::Handled();
}

FReply SSektorCTeleportMenu::HandleCloseClicked()
{
	if (ASektorCPlayerController* PC = OwnerController.Get())
	{
		PC->CloseTeleportMenu();
	}
	return FReply::Handled();
}

void SSektorCTeleportMenu::HandleDestinationHovered(int32 DestinationIndex)
{
	HoveredIndex = DestinationIndex;
}

void SSektorCTeleportMenu::HandleDestinationUnhovered(int32 DestinationIndex)
{
	if (HoveredIndex == DestinationIndex)
	{
		HoveredIndex = INDEX_NONE;
	}
}

FSlateColor SSektorCTeleportMenu::GetDestinationBorderColor(int32 DestinationIndex) const
{
	return (HoveredIndex == DestinationIndex)
		? FSlateColor(FLinearColor(0.92f, 0.74f, 0.28f, 0.98f))
		: FSlateColor(FLinearColor(0.32f, 0.36f, 0.44f, 0.90f));
}

FSlateColor SSektorCTeleportMenu::GetDestinationFillColor(int32 DestinationIndex) const
{
	return (HoveredIndex == DestinationIndex)
		? FSlateColor(FLinearColor(0.16f, 0.18f, 0.24f, 0.98f))
		: FSlateColor(FLinearColor(0.09f, 0.10f, 0.14f, 0.94f));
}

#undef LOCTEXT_NAMESPACE
