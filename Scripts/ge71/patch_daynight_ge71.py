import pathlib, sys

cpp_path = pathlib.Path(r"D:\SektorC\UnrealProject\SektorC\Source\SektorC\Private\SektorCDayNightManager.cpp")
text = cpp_path.read_text(encoding="utf-8")

old_sun = """\t\t\t// Smooth intensity curve: 0 below -3 deg, golden low sun at 0..4 deg, crisp winter sun at 16 deg
\t\t\tconst float HorizonFactor = FMath::SmoothStep(-2.5f, 2.5f, CurrentSunElevationDeg);
\t\t\tconst float HighSunFactor = FMath::SmoothStep(0.0f, 16.0f, CurrentSunElevationDeg);
\t\t\tconst float SunIntensity = SunMaxIntensityLux * HorizonFactor * FMath::Lerp(0.22f, 1.0f, HighSunFactor);

\t\t\t// Realistic winter color temperature: 2800K at horizon -> 5900K at noon
\t\t\tconst float SunTempK = FMath::Lerp(2800.0f, 5900.0f, FMath::SmoothStep(-1.0f, 14.0f, CurrentSunElevationDeg));

\t\t\tSunComp->bUseTemperature = true;
\t\t\tSunComp->SetTemperature(SunTempK);
\t\t\tSunComp->SetIntensity(SunIntensity);
\t\t\tSunComp->SetIndirectLightingIntensity(1.0f + 0.5f * (1.0f - HighSunFactor)); // GE-64 low-sun soft bounce"""

new_sun = """\t\t\t// GE-71: December-normalized Chemnitz winter sun curve (peaks ~15.8 deg at noon)
\t\t\tconst float HorizonFactor = FMath::SmoothStep(-2.5f, 2.0f, CurrentSunElevationDeg);
\t\t\tconst float HighSunFactor = FMath::SmoothStep(0.0f, 12.0f, CurrentSunElevationDeg);
\t\t\tconst float EffectiveSunMax = FMath::Max(SunMaxIntensityLux, 14.5f);
\t\t\tconst float SunIntensity = EffectiveSunMax * HorizonFactor * FMath::Lerp(0.32f, 1.0f, HighSunFactor);

\t\t\t// Crisp, bright winter daylight: 3100K at horizon -> 6100K clear winter noon
\t\t\tconst float SunTempK = FMath::Lerp(3100.0f, 6100.0f, FMath::SmoothStep(-1.0f, 11.0f, CurrentSunElevationDeg));

\t\t\tSunComp->bUseTemperature = true;
\t\t\tSunComp->SetTemperature(SunTempK);
\t\t\tSunComp->SetIntensity(SunIntensity);
\t\t\tSunComp->SetIndirectLightingIntensity(FMath::Lerp(1.55f, 1.85f, HighSunFactor)); // GE-71 strong snow-bounce indirect"""

old_atmo = """void ASektorCDayNightManager::UpdateAtmosphereAndFog()
{
\t// GE-64: soft diffuse twilight / low-sun band (-6..+12 deg) - winter snow bounce
\tconst float Elev = CurrentSunElevationDeg;
\tconst float TwilightBump = FMath::SmoothStep(-8.0f, -3.0f, Elev) * (1.0f - FMath::SmoothStep(6.0f, 14.0f, Elev));

\t// SkyLight smooth day/twilight/night intensity (+ twilight boost hump)
\tif (IsValid(SkyLight))
\t{
\t\tif (USkyLightComponent* SkyComp = SkyLight->GetLightComponent())
\t\t{
\t\t\tconst float DayFactor = FMath::SmoothStep(-7.0f, 6.0f, Elev);
\t\t\tconst float BaseSky = FMath::Lerp(SkyLightNightIntensity, SkyLightDayIntensity, DayFactor);
\t\t\tconst float TargetSkyIntensity = BaseSky + 0.75f * TwilightBump;
\t\t\tSkyComp->SetIntensity(TargetSkyIntensity);
\t\t\tSkyComp->SetIndirectLightingIntensity(1.0f + 0.35f * TwilightBump);
\t\t\tSkyComp->bLowerHemisphereIsBlack = false;
\t\t\tconst FLinearColor SnowBounceDay(0.42f, 0.46f, 0.52f, 1.0f);
\t\t\tconst FLinearColor SnowBounceDusk(0.30f, 0.32f, 0.42f, 1.0f);
\t\t\tconst FLinearColor SnowBounceNight(0.035f, 0.045f, 0.075f, 1.0f);
\t\t\tconst FLinearColor Lower = (Elev >= 0.0f)
\t\t\t\t? FMath::Lerp(SnowBounceDusk, SnowBounceDay, FMath::SmoothStep(0.0f, 12.0f, Elev))
\t\t\t\t: FMath::Lerp(SnowBounceNight, SnowBounceDusk, FMath::SmoothStep(-9.0f, 0.0f, Elev));
\t\t\tSkyComp->SetLowerHemisphereColor(Lower);
\t\t}
\t}

\t// ExponentialHeightFog smooth winter day haze -> brighter blue-warm twilight -> deep Noir night blue
\tif (IsValid(HeightFog))
\t{
\t\tif (UExponentialHeightFogComponent* FogComp = HeightFog->GetComponent())
\t\t{
\t\t\tconst FLinearColor DayFog(0.56f, 0.72f, 0.94f, 1.0f);
\t\t\tconst FLinearColor DuskFog(0.58f, 0.50f, 0.60f, 1.0f);
\t\t\tconst FLinearColor NightFog(0.032f, 0.052f, 0.105f, 1.0f);

\t\t\tFLinearColor TargetFog;
\t\t\tif (Elev >= 0.0f)
\t\t\t{
\t\t\t\tconst float T = FMath::SmoothStep(0.0f, 10.0f, Elev);
\t\t\t\tTargetFog = FMath::Lerp(DuskFog, DayFog, T);
\t\t\t}
\t\t\telse
\t\t\t{
\t\t\t\tconst float T = FMath::SmoothStep(-10.0f, 0.0f, Elev);
\t\t\t\tTargetFog = FMath::Lerp(NightFog, DuskFog, T);
\t\t\t}

\t\t\tFogComp->SetFogInscatteringColor(TargetFog);
\t\t}
\t}
}"""

new_atmo = """void ASektorCDayNightManager::UpdateAtmosphereAndFog()
{
\t// GE-71: Bright, open December winter daylight (12..16 deg noon) while preserving moody dusk & night
\tconst float Elev = CurrentSunElevationDeg;
\tconst float DayFactor = FMath::SmoothStep(-5.0f, 8.0f, Elev);
\tconst float NoonFactor = FMath::SmoothStep(2.0f, 12.0f, Elev);
\tconst float TwilightBump = FMath::SmoothStep(-8.0f, -3.0f, Elev) * (1.0f - FMath::SmoothStep(4.0f, 10.0f, Elev));

\t// SkyLight: strong open winter sky + bright snow ground-bounce at midday, dark atmospheric night
\tif (IsValid(SkyLight))
\t{
\t\tif (USkyLightComponent* SkyComp = SkyLight->GetLightComponent())
\t\t{
\t\t\tconst float EffectiveSkyDay = FMath::Max(SkyLightDayIntensity, 2.85f);
\t\t\tconst float BaseSky = FMath::Lerp(SkyLightNightIntensity, EffectiveSkyDay, DayFactor);
\t\t\tconst float TargetSkyIntensity = BaseSky + 0.35f * TwilightBump;
\t\t\tSkyComp->SetIntensity(TargetSkyIntensity);
\t\t\tSkyComp->SetIndirectLightingIntensity(FMath::Lerp(1.15f, 1.85f, DayFactor));
\t\t\tSkyComp->bLowerHemisphereIsBlack = false;
\t\t\tconst FLinearColor SnowBounceDay(0.72f, 0.78f, 0.88f, 1.0f);
\t\t\tconst FLinearColor SnowBounceDusk(0.32f, 0.35f, 0.46f, 1.0f);
\t\t\tconst FLinearColor SnowBounceNight(0.035f, 0.045f, 0.075f, 1.0f);
\t\t\tconst FLinearColor Lower = (Elev >= 0.0f)
\t\t\t\t? FMath::Lerp(SnowBounceDusk, SnowBounceDay, FMath::SmoothStep(0.0f, 10.0f, Elev))
\t\t\t\t: FMath::Lerp(SnowBounceNight, SnowBounceDusk, FMath::SmoothStep(-9.0f, 0.0f, Elev));
\t\t\tSkyComp->SetLowerHemisphereColor(Lower);
\t\t}
\t}

\t// ExponentialHeightFog: crisp airy winter midday haze -> warm-blue twilight -> deep Noir night blue
\tif (IsValid(HeightFog))
\t{
\t\tif (UExponentialHeightFogComponent* FogComp = HeightFog->GetComponent())
\t\t{
\t\t\tconst FLinearColor DayFog(0.76f, 0.85f, 0.96f, 1.0f);
\t\t\tconst FLinearColor DuskFog(0.58f, 0.50f, 0.60f, 1.0f);
\t\t\tconst FLinearColor NightFog(0.032f, 0.052f, 0.105f, 1.0f);

\t\t\tFLinearColor TargetFog;
\t\t\tif (Elev >= 0.0f)
\t\t\t{
\t\t\t\tconst float T = FMath::SmoothStep(0.0f, 10.0f, Elev);
\t\t\t\tTargetFog = FMath::Lerp(DuskFog, DayFog, T);
\t\t\t}
\t\t\telse
\t\t\t{
\t\t\t\tconst float T = FMath::SmoothStep(-10.0f, 0.0f, Elev);
\t\t\t\tTargetFog = FMath::Lerp(NightFog, DuskFog, T);
\t\t\t}

\t\t\tFogComp->SetFogInscatteringColor(TargetFog);
\t\t\tFogComp->SetFogDensity(FMath::Lerp(0.015f, 0.0045f, NoonFactor));
\t\t\tFogComp->SetFogMaxOpacity(FMath::Lerp(0.32f, 0.16f, NoonFactor));
\t\t\tFogComp->SetStartDistance(FMath::Lerp(1200.0f, 3800.0f, NoonFactor));
\t\t}
\t}
}"""

had_crlf = "\r\n" in text
norm = text.replace("\r\n", "\n")

if old_sun not in norm:
    print("ERROR: old_sun not found!", file=sys.stderr)
    sys.exit(1)
if old_atmo not in norm:
    print("ERROR: old_atmo not found!", file=sys.stderr)
    sys.exit(1)

norm = norm.replace(old_sun, new_sun, 1).replace(old_atmo, new_atmo, 1)
out = norm.replace("\n", "\r\n") if had_crlf else norm
cpp_path.write_text(out, encoding="utf-8")
print("PATCH_CPP_OK")
