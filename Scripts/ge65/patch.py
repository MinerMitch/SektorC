import re,shutil,os
S=r"D:\SektorC\UnrealProject\SektorC\Source\SektorC"
def P(rel): return os.path.join(S,rel)
def edit(rel,fn,tag):
    p=P(rel); t=open(p,encoding='utf-8-sig').read()
    if 'GE65' in t: print('skip',rel); return
    shutil.copy(p,p+'.bak_ge65'); n=fn(t)
    assert n!=t, rel
    open(p,'w',encoding='utf-8').write(n); print('ok',rel)
def helper(name): return '\n#include "HAL/IConsoleManager.h"\n// GE65: story missions (Camila/Kaestner) switch -> console var sc.StoryMissions (0=aus, 1=an)\nstatic bool %s()\n{\n\tstatic IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("sc.StoryMissions"));\n\treturn V && V->GetInt() != 0;\n}\n' % name
def after_includes(t,txt):
    m=list(re.finditer(r'^#include .*$',t,re.M))[-1]; return t[:m.end()]+'\n'+txt+t[m.end():]
def sub1(pat,rep,t):
    n,c=re.subn(pat,rep,t,count=1); assert c==1,pat; return n
# Subsystem
def fsub(t):
    t=after_includes(t,'\n#include "HAL/IConsoleManager.h"\n// GE65: Schalter fuer die Story-Missionen von Camila & Dr. Kaestner (0 = Standby, 1 = aktiv). Dauerhaft: DefaultEngine.ini [ConsoleVariables] sc.StoryMissions=1\nstatic TAutoConsoleVariable<int32> CVarSektorCStoryMissions(TEXT("sc.StoryMissions"), 0, TEXT("SektorC: Story-Missionen Camila/Kaestner (0=aus/Standby, 1=an)"), ECVF_Default);\nstatic bool SC_StoryOn_Sub() { return CVarSektorCStoryMissions.GetValueOnGameThread() != 0; }\n')
    t=sub1(r'(void USektorCSurveillanceSubsystem::Tick\(float DeltaTime\)\s*\{\s*Super::Tick\(DeltaTime\);)', r'\1\n\n\tif (!SC_StoryOn_Sub()) // GE65 Standby\n\t{\n\t\tLatestAlertMessage.Reset();\n\t\tbShadowProtocolOverlayActive = false;\n\t\treturn;\n\t}', t)
    t=sub1(r'(void USektorCSurveillanceSubsystem::ToggleShadowProtocolOverlay\(\)\s*\{)', r'\1\n\tif (!SC_StoryOn_Sub()) { return; } // GE65', t)
    t=sub1(r'(bool USektorCSurveillanceSubsystem::TriggerShadowProtocolHack\(APlayerController\* PC\)\s*\{)', r'\1\n\tif (!SC_StoryOn_Sub()) { return false; } // GE65', t)
    t=sub1(r'(void USektorCSurveillanceSubsystem::PushHudAlert\([^)]*\)\s*\{)', r'\1\n\tif (!SC_StoryOn_Sub()) { return; } // GE65', t)
    return t
edit('SektorCSurveillanceSubsystem.cpp',fsub,1)
for cls in ['SektorCInformantNPC','SektorCFalseTrail','SektorCSurveillanceCamera']:
    def f(t,cls=cls):
        t=after_includes(t,helper('SC_StoryOn_'+cls))
        return sub1(r'(void A%s::BeginPlay\(\)\s*\{\s*Super::BeginPlay\(\);)'%cls, r'\1\n\n\tif (!SC_StoryOn_%s()) // GE65 Standby: Actor bleibt im Level, ist aber unsichtbar, ohne Kollision und ohne Tick\n\t{\n\t\tSetActorHiddenInGame(true);\n\t\tSetActorEnableCollision(false);\n\t\tSetActorTickEnabled(false);\n\t\treturn;\n\t}'%cls, t)
    edit(cls+'.cpp',f,1)
def fhud(t):
    t=after_includes(t,helper('SC_StoryOn_HUD'))
    t=sub1(r'if \(Sub\)\s*\{\s*DrawSurveillancePanels\(Sub, Font, SmallFont\);\s*\}\s*DrawMinimap\(Sub, Font, SmallFont\);', 'const bool bStoryOn = SC_StoryOn_HUD(); // GE65\n\t\tif (Sub && bStoryOn)\n\t\t{\n\t\t\tDrawSurveillancePanels(Sub, Font, SmallFont);\n\t\t}\n\t\tDrawMinimap(bStoryOn ? Sub : nullptr, Font, SmallFont);', t)
    t=sub1(r'(void ASektorCHUD::DrawMinimap\([^)]*\)\s*\{)', r'\1\n\tconst bool bStoryMarkers = SC_StoryOn_HUD(); // GE65', t)
    for c in ['ASektorCFalseTrail','ASektorCSurveillanceCamera','ASektorCInformantNPC']:
        t=sub1(r'(\n\s*)(for \(TActorIterator<%s> It\(World\); It; \+\+It\))'%c, r'\1if (bStoryMarkers) // GE65\1\2', t)
    return t
edit('SektorCHUD.cpp',fhud,1)
def fdn(t):
    t=after_includes(t,'#include "Camera/PlayerCameraManager.h"\n#include "GameFramework/Pawn.h"\n')
    blk=r'''\1

	// GE65: Dynamischer Spieler-Schneefall - der Actor mit Tag "SC_PlayerSnowfall" folgt Kamera/Pawn (zu Fuss oder im Auto)
	if (UWorld* SnowWorld = GetWorld(); SnowWorld && SnowWorld->IsGameWorld())
	{
		static TWeakObjectPtr<AActor> SC_SnowActor;
		static TWeakObjectPtr<UWorld> SC_SnowWorld;
		if (SC_SnowWorld.Get() != SnowWorld || !SC_SnowActor.IsValid())
		{
			SC_SnowWorld = SnowWorld;
			SC_SnowActor.Reset();
			for (TActorIterator<AActor> It(SnowWorld); It; ++It)
			{
				if (It->ActorHasTag(TEXT("SC_PlayerSnowfall"))) { SC_SnowActor = *It; break; }
			}
		}
		APlayerController* SnowPC = SnowWorld->GetFirstPlayerController();
		AActor* SnowActor = SC_SnowActor.Get();
		if (SnowActor && SnowPC)
		{
			APawn* SnowPawn = SnowPC->GetPawn();
			const FVector Focus = SnowPC->PlayerCameraManager ? SnowPC->PlayerCameraManager->GetCameraLocation()
				: (SnowPawn ? SnowPawn->GetActorLocation() : SnowActor->GetActorLocation());
			FVector Vel = SnowPawn ? SnowPawn->GetVelocity() : FVector::ZeroVector;
			Vel.Z = 0.f;
			const FVector Lead = Vel.GetClampedToMaxSize(4000.f) * 0.35f; // bis 14 m Vorlauf bei schneller Autofahrt
			const FVector Target(Focus.X + Lead.X, Focus.Y + Lead.Y, Focus.Z - 300.f);
			const FVector Cur = SnowActor->GetActorLocation();
			const FVector NewLoc = FVector::Dist(Cur, Target) > 20000.f ? Target : FMath::VInterpTo(Cur, Target, DeltaTime, 5.f);
			SnowActor->SetActorLocation(NewLoc, false, nullptr, ETeleportType::TeleportPhysics);
		}
	}'''
    return sub1(r'(void ASektorCDayNightManager::Tick\(float DeltaTime\)\s*\{\s*Super::Tick\(DeltaTime\);)', blk, t)
edit(r'Private\SektorCDayNightManager.cpp',fdn,1)
