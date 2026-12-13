#include "HarborMode.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"
#include "UnrealClient.h"

bool AHarborMode::PrepareReach()
{
    TArray<uint8> Bytes;
    if(!Coast||!LoadLeaf()||!FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectContentDir()/TEXT("Layout/reach.bin")))){
        UE_LOG(LogTemp,Error,TEXT("Regenerate the reach meshes with tools/touch.py"));return false;
    }
    FMemoryReader Ar(Bytes);
    auto I=[&](){int32 N=0;Ar<<N;return N;};
    auto F=[&](){float X=0;Ar<<X;return X;};
    auto V=[&](){const float X=F(),Y=F(),Z=F();return FVector(X,Y,Z);};
    if(I()!=61104||I()!=8)return false;
    Rig.SetNum(8);
    auto* Skin=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Coast/M_Reach.M_Reach"));
    auto* Cloth=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Coast/M_QuayDetail.M_QuayDetail"));
    auto* Foliage=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Coast/M_Lamina.M_Lamina"));
    auto* Clay=LoadObject<UStaticMesh>(nullptr,TEXT("/Game/Coast/SM_planter_pot_clay.SM_planter_pot_clay"));
    if(!Skin||!Cloth||!Foliage||!Clay){UE_LOG(LogTemp,Error,TEXT("Missing hand or plant content"));return false;}
    for(int32 Part=0;Part<8;++Part){
        const int32 Slot=I(),Count=I(),N=I();
        if(!Rig.IsValidIndex(Slot)||Rig[Slot].IsValid()||Count<3||Count>250000||N<3||N>1500000||N%3)return false;
        TArray<FVector> P,Normals;
        TArray<FVector2D> UV;
        TArray<FProcMeshTangent> T;TArray<FColor> Colors;
        P.Reserve(Count);UV.Reserve(Count);Normals.Reserve(Count);Colors.Reserve(Count);T.Reserve(Count);
        for(int32 j=0;j<Count;++j){
            P.Add(V());Normals.Add(V());T.Emplace(V(),Slot==1);
            const float X=F(),Y=F();UV.Emplace(X,Y);
            uint8 R=0,G=0,B=0,A=0;Ar<<R<<G<<B<<A;
            Colors.Emplace(R,G,B,A);
        }
        TArray<int32> Idx;
        Idx.SetNumUninitialized(N);
        Ar.Serialize(Idx.GetData(),N*4);
        if(Ar.IsError())return false;
        for(int32 Index:Idx)if(!P.IsValidIndex(Index))return false;
        auto* Mesh=NewObject<UProceduralMeshComponent>(Coast.Get());
        Mesh->SetMobility(EComponentMobility::Movable);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetVisibility(Slot>=6);
        Mesh->SetWorldLocationAndRotation(PlantPoint,PlantRotation);
        Mesh->RegisterComponent();
        Mesh->CreateMeshSection(0,P,Idx,Normals,UV,Colors,T,false);
        Mesh->SetMaterial(0,Slot<4?Skin:Slot==7?Foliage:Cloth);
        Rig[Slot]=Mesh;
    }
    auto* Pot=NewObject<UStaticMeshComponent>(Coast.Get());
    Pot->SetMobility(EComponentMobility::Movable);
    Pot->SetStaticMesh(Clay);
    Pot->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    const auto Box=Clay->GetBounds();
    const FVector Scale=FVector(51.,51.,45.)/(2.*Box.BoxExtent.ComponentMax(FVector(.01)));
    const FVector Pivot(Box.Origin.X,Box.Origin.Y,Box.Origin.Z-Box.BoxExtent.Z);
    Pot->SetWorldTransform(FTransform(FQuat::Identity,PotCentre()-Pivot*Scale,Scale));
    Pot->RegisterComponent();
    PlaceLeaf(true);
    LeafParts[0].Mesh->SetVisibility(true);
    UE_LOG(LogTemp,Display,TEXT("SALTMERE Reach ready, 2 hands, 2 forearms, clay planter, target %s"),*PlantPoint.ToString());
    return true;
}

bool AHarborMode::WithinReach() const
{
    const FVector ToLeaf=PlantPoint-Pos;
    return Interactive&&!Fly&&ToLeaf.SizeSquared()<=FMath::Square(117.)
        && FVector::DotProduct(Look.Vector(),ToLeaf.GetSafeNormal())>.685
        && FVector::DotProduct(PlantRotation.RotateVector(FVector::RightVector),ToLeaf.GetSafeNormal2D())>.15;
}

void AHarborMode::ShowHands(int32 Mode)
{
    if(Mode==Hands)return;
    if(Mode&&Reference)SetReference(false);
    Hands=Mode;
    if(Mode)Notice=0.;
}

void AHarborMode::WalkPose(float D)
{
    auto* C=Eye->GetCameraComponent();
    Raise=FMath::Clamp(Raise+FMath::Min(.08f,D)*(Hands?2.23:-3.66),0.,1.);
    Magnify=FMath::Clamp(Magnify+FMath::Min(.08f,D)*(Hands==2?2.19:-3.31),0.,1.);
    const double Mix=Raise*Raise*(3.-2.*Raise);
    const double Close=Magnify*Magnify*(3.-2.*Magnify)*Mix;
    FRotator Head=Look;
    Head.Pitch=FMath::Lerp(Look.Pitch,-53.5,Mix)+Close*13.9;
    C->SetFieldOfView(71.f+float(8.*Mix-29.*Close));
    Eye->SetActorLocationAndRotation(Pos,Head);
    const FRotator Body(0.,Look.Yaw,0.);
    for(int32 i=0;i<2;++i){
        const double Side=i==0?-1.:1.;
        const double Motion=WaterTime*1.94+i*.86;
        const double Lift=.36*FMath::Sin(Motion)+.084*FMath::Cos(4.65*Motion);
        const FVector Wrist(23.4+3.05*Close+1.23*Side+.25*FMath::Cos(Motion),
            Side*(13.41-3.21*Close+.26*FMath::Sin(Motion)),
            -36.5+8.8*Close+Lift-1.42*Side-41.*(1.-Mix));
        // Supinate the left forearm as the hands come up for inspection.
        // Turning through the thumb side keeps the elbow behind the wrists.
        const double Roll=i==0?-139.*Close:13.*Close;
        const FRotator Turn(2.7-6.2*Close+2.55*Side+1.14*FMath::Sin(Motion)-42.*(1.-Mix),
            Side*(-10.14+2.93*Close+2.44*Side+.77*FMath::Cos(Motion)),
            Roll+Side*(6.4-6.25*Side+5.1*FMath::Sin(.73*Motion)));
        const FVector Place=Pos+Body.RotateVector(Wrist);
        const FQuat Rotation=Body.Quaternion()*Turn.Quaternion();
        for(int index=i;index<6;index+=2){
            if(!Rig.IsValidIndex(index)||!Rig[index].IsValid())continue;
            auto* Mesh=Rig[index].Get();
            if(Mix>0.)Mesh->SetWorldLocationAndRotation(Place,Rotation);
            if(Mesh->IsVisible()!=(Mix>0.))Mesh->SetVisibility(Mix>0.);
        }
    }
}

void AHarborMode::StartTouch()
{
    Notice=0.;
    if(!WithinReach()){Notice=2.25;return;}
    if(Reference)SetReference(false);
    ShowHands(0);Raise=Magnify=0.;WalkPose(0.);
    AtShrub=true;TouchAge=0.;InspectLeaf=0.;
    ReturnPoint=Pos;
    LeafFrame(0.);
    UE_LOG(LogTemp,Display,TEXT("SALTMERE touch at %.1f cm"),FVector::Dist(Pos,PlantPoint));
}

void AReachHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* Game=GetWorld()->GetAuthGameMode<AHarborMode>();
    if(!Game||!Game->Interactive||!Canvas||!Game->Hints||Game->Reference)return;
    const float W=Canvas->SizeX,H=Canvas->SizeY;
    const float S=FMath::Clamp(W/1560.f,.85f,2.4f);
    UFont* Font=GEngine->GetMediumFont();
    const FLinearColor Ink(.014f,.019f,.018f,.84f),Warm(.988f,.767f,.402f),Paper(.976f,.966f,.914f);
    auto Label=[&](const FString& Text,float X,float Y,FLinearColor Color){
        float TW=0.,TH=0.;
        GetTextSize(Text,TW,TH,Font,S);
        const float L=FMath::Clamp(X-TW*.5f,14.f*S,W-TW-14.f*S);
        DrawRect(Ink,L-11*S,Y-7*S,TW+22*S,TH+14*S);
        DrawText(Text,Color,L,Y,Font,S);
    };
    if(Game->InspectLeaf>=0.){
        if(!Game->AtShrub)Label(TEXT("L   Return to the quay"),.5f*W,H-54*S,Paper);
        else if(Game->TouchAge<1.)Label(TEXT("E   Release leaf"),.5f*W,H-54*S,Paper);
        return;
    }
    if(Game->Fly)return;
    if(Game->Hands){
        Label(Game->Hands==1?TEXT("H   Look closer       R   Lower arms       WASD   Walk"):TEXT("R   Forearms       H   Lower hands       WASD   Walk"),.5f*W,H-53*S,Paper);
        return;
    }
    if(Game->Raise>.01)return;
    const bool Reach=Game->WithinReach();
    const FVector Target=Game->PlantPoint;
    const FVector Delta=Target-Game->Pos;
    bool Mark=false;
    if(Delta.Size()<485.&&FVector::DotProduct(Delta.GetSafeNormal(),Game->Look.Vector())>.68){
        const FVector Screen=Project(Target);
        const float X=float(Screen.X),Y=float(Screen.Y);
        if(X>12*S&&X<W-12*S&&Y>40*S&&Y<H-39*S){
            Mark=true;
            const FLinearColor Gold=Reach?Warm:Paper;
            DrawRect(Ink,X-4*S,Y-4*S,S*8,S*8);DrawRect(Gold,X-2.5f*S,Y-2.5f*S,S*5,S*5);
            DrawLine(X,Y-6*S,X,Y-26*S,Gold,1.3f*S);
            Label(Reach?TEXT("E   Touch leaf"):TEXT("Move closer"),X,Y-55*S,Gold);
        }
    }
    FString Tip=TEXT("R   Arms       H   Hands       WASD   Walk       Tab   Hide hints");
    if(Reach&&!Mark)Tip=TEXT("E   Touch leaf       Use the mouse to look at the plant");
    if(Game->Notice>0.)Tip=TEXT("Face the leaf and move within reach");
    Label(Tip,.5f*W,H-53*S,Paper);
}

// The offscreen check sends real key events to the game controller. It never
// moves the camera or rewrites player coordinates to get a passing result.
void AHarborMode::ReachPlayback()
{
    auto* PC=GetWorld()->GetFirstPlayerController();
    if(!PC)return;
    auto Key=[&](FKey K,int32 First,int32 End){
        if(Demo==First||Demo==End){
            FInputKeyEventArgs Event(GetWorld()->GetGameViewport()->Viewport,
                FInputDeviceId::CreateFromInternalId(0),K,Demo==First?IE_Pressed:IE_Released,FPlatformTime::Cycles64());
            PC->InputKey(Event);
        }
    };
    if(!DemoFilm)Key(EKeys::E,25,27);
    Key(EKeys::R,68,70);
    Key(EKeys::H,119,121);
    Key(EKeys::W,171,188);
    Key(EKeys::Down,182,193);
    Key(EKeys::E,221,223);
    Key(EKeys::S,550,559);
    if(DemoFilm)Key(EKeys::Up,550,561);
    if(!DemoFilm){
        Key(EKeys::W,565,574);
        Key(EKeys::E,573,575);
        Key(EKeys::BackSpace,617,619);
        Key(EKeys::H,632,634);
        Key(EKeys::BackSpace,656,658);
        Key(EKeys::Tab,659,661);
        Key(EKeys::Tab,671,673);
        Key(EKeys::L,680,682);
        Key(EKeys::L,701,703);
    }
}

void AHarborMode::RecordReach()
{
    if(Demo==0)UGameViewportClient::OnScreenshotCaptured().AddUObject(this,&AHarborMode::QueueFrame);
    auto Check=[&](bool Ok,const TCHAR* Stage){
        UE_LOG(LogTemp,Display,TEXT("SALTMERE step %d %s %s pos %s pitch %.2f"),Demo,Stage,
            Ok?TEXT("PASS"):TEXT("FAIL"),*Pos.ToString(),Eye->GetActorRotation().Pitch);
        if(!Ok)FrameError=true;
        ++DemoChecks;
        if(!DemoFilm){
            FramePath=FPaths::ProjectSavedDir()/FString::Printf(TEXT("ReachStudy/%s.png"),Stage);
            FScreenshotRequest::RequestScreenshot(FramePath,false,false);
        }
    };
    if(Demo==53&&!DemoFilm)Check(Notice>0.&&InspectLeaf<0.&&!WithinReach(),TEXT("Distance"));
    if(Demo==62)Check(Hands==0&&!AtShrub,TEXT("Walk"));
    if(Demo==106)Check(Hands==1&&Raise>.99&&Rig[0]->IsVisible(),TEXT("Arms"));
    if(Demo==149)Check(Hands==2&&Magnify>.99&&Rig[1]->IsVisible(),TEXT("Hands"));
    if(Demo==209)Check(WithinReach()&&Hands==0&&!Rig[0]->IsVisible(),TEXT("Plant"));
    if(Demo==236)Check(AtShrub&&TouchAge>0.&&TouchAge<1.,TEXT("Approach"));
    if(Demo==318)Check(AtShrub&&InspectLeaf>2.&&InspectLeaf<4.&&LeafParts[1].Mesh->IsVisible(),TEXT("Contact"));
    if(Demo==487)Check(AtShrub&&InspectLeaf>9.,TEXT("Macro"));
    if(Demo==543)Check(InspectLeaf<0.&&!AtShrub&&Pos.Equals(ReturnPoint,.01)&&!LeafKey.IsValid()&&LeafParts[0].Mesh->IsVisible(),TEXT("Returned"));
    if(Demo==562)Check(FVector::Dist(Pos,ReturnPoint)>90.&&InspectLeaf<0.,TEXT("Resume"));
    if(Demo==608)Check(AtShrub,TEXT("Again"));
    if(Demo==624)Check(!AtShrub&&InspectLeaf<0.&&Pos.Equals(ReturnPoint,.01),TEXT("Cancel"));
    if(Demo==666)Check(!Hints,TEXT("HideHints"));
    if(Demo==675)Check(Hints&&Hands==0&&Raise<.01,TEXT("Lower"));
    if(Demo==696)Check(InspectLeaf>=0.&&!AtShrub,TEXT("Fixed"));
    if(Demo==708)Check(InspectLeaf<0.&&!LeafKey.IsValid(),TEXT("FixedExit"));
    if(DemoFilm&&Demo>=44&&Demo<572){
        FramePath=FPaths::ProjectSavedDir()/FString::Printf(TEXT("ReachStudy/Frame%04d.png"),Demo-44);
        FScreenshotRequest::RequestScreenshot(FramePath,false,false);
    }
    if(++Demo>=(DemoFilm?576:712)){
        UGameViewportClient::OnScreenshotCaptured().RemoveAll(this);DrainFrames(0);
        if(DemoChecks!=(DemoFilm?9:16))FrameError=true;
        UE_LOG(LogTemp,Display,TEXT("SALTMERE reach checked %d steps, errors %d"),DemoChecks,int(FrameError));
        FPlatformMisc::RequestExitWithStatus(false,FrameError?1:0);
    }
}
