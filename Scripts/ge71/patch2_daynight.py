import pathlib, sys

p = pathlib.Path(r"D:\SektorC\UnrealProject\SektorC\Source\SektorC\Private\SektorCDayNightManager.cpp")
text = p.read_text(encoding="utf-8")
had_crlf = "\r\n" in text
norm = text.replace("\r\n", "\n")

replacements = [
    ("const float EffectiveSkyDay = FMath::Max(SkyLightDayIntensity, 2.85f);",
     "const float EffectiveSkyDay = FMath::Max(SkyLightDayIntensity, 6.5f);"),
    ("SkyComp->SetIndirectLightingIntensity(FMath::Lerp(1.15f, 1.85f, DayFactor));",
     "SkyComp->SetIndirectLightingIntensity(FMath::Lerp(1.15f, 2.25f, DayFactor));"),
    ("const FLinearColor SnowBounceDay(0.72f, 0.78f, 0.88f, 1.0f);",
     "const FLinearColor SnowBounceDay(0.90f, 0.94f, 1.00f, 1.0f);"),
    ("const float EffectiveSunMax = FMath::Max(SunMaxIntensityLux, 14.5f);",
     "const float EffectiveSunMax = FMath::Max(SunMaxIntensityLux, 13.5f);"),
]

for old, new in replacements:
    if old not in norm:
        print("ERROR missing:", old, file=sys.stderr)
        sys.exit(1)
    norm = norm.replace(old, new, 1)

p.write_text(norm.replace("\n", "\r\n") if had_crlf else norm, encoding="utf-8")
print("PATCH2_CPP_OK")
