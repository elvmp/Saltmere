#include "HarborMode.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
#include "Misc/FileHelper.h"
#include "Serialization/MemoryReader.h"

void AHarborMode::LeaveLeaf()
{
    InspectLeaf=-1.;AtShrub=false;TouchAge=0.;
    if(LeafBounce.IsValid())LeafBounce->SetVisibility(false);
    if(LeafKey.IsValid()){
        LeafKey->SetIntensity(PreviousKey);
        LeafKey->SetLightSourceAngle(PreviousAngle);
        LeafKey.Reset();
    }
    for(auto& Part:LeafParts)if(auto* M=Part.Mesh.Get())M->SetVisibility(false);
    if(Interactive && !LeafParts.IsEmpty()){
        PlaceLeaf(true);
        auto& Blade=LeafParts[0];
        Blade.Moving=Blade.P;
        for(auto& Weight:Blade.Weights)Weight.B=0;
        if(auto* M=Blade.Mesh.Get()){
            M->UpdateMeshSection(0,Blade.P,Blade.N,{},Blade.Weights,Blade.T);
            M->SetVisibility(true);
        }
    }
    auto* C=Eye->GetCameraComponent();
    C->SetFieldOfView(71.);
    auto& PP=C->PostProcessSettings;
    PP.bOverride_DepthOfFieldSensorWidth=false;
    PP.bOverride_DepthOfFieldFocalDistance=false;
    PP.bOverride_DepthOfFieldFstop=false;
    PP.bOverride_DepthOfFieldMinFstop=false;
    Eye->SetActorLocationAndRotation(Pos,Look);
}

// A small moving set in front of the quay. Local coordinates are centimetres
// relative to the resting point of contact. The two surfaces share the load.
bool AHarborMode::LoadLeaf()
{
    const FVector Origin(-234.,398.,138.);
    if(LeafParts.IsEmpty()){
        TArray<uint8> Bytes;
        if(!FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectContentDir()/TEXT("Layout/botany.bin")))){
            UE_LOG(LogTemp,Error,TEXT("Rebuild the leaf study with tools/touch.py"));return false;
        }
        FMemoryReader Ar(Bytes);
        auto I=[&](){int32 N=0;Ar<<N;return N;};
        auto F=[&](){float X=0;Ar<<X;return X;};
        auto V=[&](){const float X=F(),Y=F(),Z=F();return FVector(X,Y,Z);};
        if(I()!=97152){ UE_LOG(LogTemp,Error,TEXT("Regenerate pinch geometry with tools/touch.py"));return false; }
        for(int k=0;k<3;k++){
            const int32 Count=I(),N=I();
            if((k && Count!=371*241)||Count<1||Count>500000||N<1||N>3000000)return false;
            FLeafPart& B=LeafParts.AddDefaulted_GetRef();
            TArray<FVector2D> UV;
            for(int j=0;j<Count;j++){
                B.P.Add(V());B.N.Add(V());B.T.Emplace(V(),k==2);
                const float U=F(),W=F();UV.Emplace(U,W);
                uint8 R=0,G=0,Blue=0,A=0;Ar<<R<<G<<Blue<<A;
                B.Weights.Emplace(R,G,Blue,A);
            }
            TArray<int32> Idx;
            Idx.SetNumUninitialized(N);Ar.Serialize(Idx.GetData(),N*4);
            if(Ar.IsError())return false;
            auto* Mesh=NewObject<UProceduralMeshComponent>(Coast.Get());
            Mesh->SetMobility(EComponentMobility::Movable);
            Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Mesh->SetWorldLocation(Origin);
            Mesh->SetVisibility(false);
            Mesh->RegisterComponent();
            if(k)B.Strain.Init(FVector2D::ZeroVector,Count);
            Mesh->CreateMeshSection(0,B.P,Idx,B.N,UV,B.Strain,{},{},B.Weights,B.T,false);
            auto* Mat=LoadObject<UMaterialInterface>(nullptr,k?TEXT("/Game/Coast/M_Pad.M_Pad"):TEXT("/Game/Coast/M_Lamina.M_Lamina"));
            if(Mat)Mesh->SetMaterial(0,Mat);else UE_LOG(LogTemp,Error,TEXT("Missing leaf study material %d"),k);
            B.Mesh=Mesh;B.Moving=B.P;B.Rotated=B.N;B.Turned=B.T;
            UE_LOG(LogTemp,Display,TEXT("SALTMERE leaf part %d at %s, radius %.3f, visible %d"),k,*Mesh->GetComponentLocation().ToString(),Mesh->Bounds.SphereRadius,(int)Mesh->IsVisible());
        }
        auto* Bounce=NewObject<UPointLightComponent>(Coast.Get());
        Bounce->SetMobility(EComponentMobility::Movable);
        Bounce->SetWorldLocation(Origin+FVector(1.6,-10.9,5.3));
        Bounce->SetLightColor(FLinearColor(.655f,.944f,1.f));
        float FillLux=23.5f;
        FParse::Value(FCommandLine::Get(),TEXT("PinchFill="),FillLux);
        Bounce->SetIntensity(FMath::Clamp(FillLux,0.f,80.f));Bounce->SetSourceRadius(5.2f);
        Bounce->SetAttenuationRadius(45.f);Bounce->SetCastShadows(false);
        Bounce->SetVisibility(false);Bounce->RegisterComponent();LeafBounce=Bounce;
        UE_LOG(LogTemp,Display,TEXT("SALTMERE leaf: %d blade, %d index and %d thumb vertices"),LeafParts[0].P.Num(),LeafParts[1].P.Num(),LeafParts[2].P.Num());
    }
    return LeafParts.Num()==3 && LeafBounce.IsValid();
}

void AHarborMode::PlaceLeaf(bool AtPlant)
{
    const FVector Base=AtPlant?PlantPoint:FVector(-234.,398.,138.);
    const FRotator Facing=AtPlant?PlantRotation:FRotator::ZeroRotator;
    for(auto& Part:LeafParts)if(auto* M=Part.Mesh.Get())M->SetWorldLocationAndRotation(Base,Facing);
    if(LeafBounce.IsValid())LeafBounce->SetWorldLocation(Base+Facing.RotateVector(FVector(1.6,-10.9,5.3)));
}

void AHarborMode::LeafFrame(double S)
{
    if(!LoadLeaf())return;
    const FVector Origin=AtShrub?PlantPoint:FVector(-234.,398.,138.);
    const FRotator Facing=AtShrub?PlantRotation:FRotator::ZeroRotator;
    PlaceLeaf(AtShrub);
    if(LeafBounce.IsValid())LeafBounce->SetVisibility(true);
    // Diffuse daylight in the hand study. Restore the actual waterfront
    // values on exit, including when the shot is abandoned mid-stroke.
    if(!LeafKey.IsValid() && Coast){
        if(auto* Sun=Coast->FindComponentByClass<UDirectionalLightComponent>()){
            LeafKey=Sun;
            PreviousKey=Sun->Intensity;
            PreviousAngle=Sun->LightSourceAngle;
            float KeyScale=.58f;
            FParse::Value(FCommandLine::Get(),TEXT("PinchKey="),KeyScale);
            Sun->SetIntensity(PreviousKey*FMath::Clamp(KeyScale,.03f,2.f));
            Sun->SetLightSourceAngle(3.85f);
            UE_LOG(LogTemp,Display,TEXT("SALTMERE close-up daylight key %.2f fill %.2f"),Sun->Intensity,LeafBounce->Intensity);
        }
    }
    auto Ease=[S](double A,double B){double t=FMath::Clamp((S-A)/(B-A),0.,1.);return t*t*(3.-2.*t);};
    // The thumb takes the underside first. Opposite excursions and a small
    // delay in the changing grip alternate sticking with sliding over a vein.
    const double Reach=Ease(.14,1.58), Release=Ease(7.06,7.86), Away=Ease(7.34,8.84);
    const double Grip=Ease(1.42,1.94)*(1.-Release);
    auto Stroke=[](double Time){
        auto Ramp=[Time](double A,double B){
            const double t=FMath::Clamp((Time-A)/(B-A),0.,1.);return t*t*(3.-2.*t);};
        return .83*Ramp(1.89,2.77)-1.44*Ramp(2.84,3.54)+1.49*Ramp(3.61,4.38)
             -1.32*Ramp(4.44,5.08)+1.13*Ramp(5.17,5.94)-.99*Ramp(6.08,6.69)+.33*Ramp(6.75,7.28);
    };
    const double Slide=Stroke(S), Follow=Stroke(S-.095), Drag=Stroke(S-.155)*Grip;
    const double Kick=FMath::Max(0.,S-7.15);
    const double Drift=(.054*FMath::Sin(2.74*S)*(1.-Grip)+.089*Release*FMath::Exp(-2.2*Kick)*FMath::Sin(Kick*10.4))*(1.-Ease(7.95,9.22));
    const double Bend=Drift-.206*Grip+.078*Drag+.023*(Slide-Follow);
    // Sample the deformed triangles, including the vein relief. In this patch
    // the blade is a regular grid before being dragged sideways by friction.
    const auto& Surface=LeafParts[0].Moving;
    constexpr int32 Columns=247,Rows=341;
    if(Surface.Num()!=Columns*Rows)return;
    // Estimate obscuration of the leaf's diffuse fill by the overlying
    // pad. Accumulate in the moving grid, then blur in physical space.
    // The sun still casts its own independent geometric shadow.
    TArray<float> Coverage;
    Coverage.Init(0.f,Surface.Num());
    auto Height=[&Surface](double X,double Y,int32& Corner){
        const FVector& OriginP=Surface[0];
        const double Du=Surface[1].X-OriginP.X,Dv=Surface[Columns].Y-OriginP.Y;
        int32 I=0;double U=0,V=0;
        double A=(X-OriginP.X)/Du,B=(Y-OriginP.Y)/Dv;
        for(int Iter=0;Iter<3;Iter++){
            const int32 Col=FMath::Clamp(int32(A),0,Columns-2), Row=FMath::Clamp(int32(B),0,Rows-2);
            I=Row*Columns+Col;
            U=(X-Surface[I].X)/(Surface[I+1].X-Surface[I].X);
            V=(Y-Surface[I].Y)/(Surface[I+Columns].Y-Surface[I].Y);
            A=Col+U;B=Row+V;
        }
        U=FMath::Clamp(U,0.,1.);V=FMath::Clamp(V,0.,1.);
        Corner=I+(U>=.5?1:0)+(V>=.5?Columns:0);
        if(U+V<1.)return (1.-U-V)*Surface[I].Z+U*Surface[I+1].Z+V*Surface[I+Columns].Z;
        return (U+V-1.)*Surface[I+Columns+1].Z+(1.-U)*Surface[I+Columns].Z+(1.-V)*Surface[I+1].Z;
    };
    for(int k=0;k<LeafParts.Num();k++){
        auto& B=LeafParts[k];auto* Mesh=B.Mesh.Get();if(!Mesh)continue;
        if(!Mesh->IsVisible())Mesh->SetVisibility(true);
        const bool Thumb=k==2;
        const double Side=Thumb?-1.:1.;
        const double Advance=Thumb?-.326*Follow:.656*Slide;
        const double Open=Thumb?.59*(1.-Ease(.1,1.38))+.46*Release:.87*(1.-Reach)+.69*Release;
        const double Left=Advance-(Thumb?.85:1.04)*(1.-Reach)-1.86*Away;
        const double Along=(Thumb?-.101:.096)*Slide+Side*(.19*(1.-Reach)+.17*Away);
        const double Roll=(Thumb?.138:.115)*Slide-.092*(1.-Reach);
        const FQuat Rotation=FQuat(FVector::ForwardVector,Roll)*FQuat(FVector::UpVector,Side*.082*Slide);
        // Integrate a bounded tangential spring in the moving leaf frame.
        // Replaying short scalar steps from first contact keeps stills, seeks
        // and arbitrary frame rates identical. Skin sticks until slip, then
        // unloads in the opposite direction when the stroke reverses.
        double Shear=0., Recoil=0., Pressure=0.;
        if(k && S>1.42 && S<8.6){
            auto Offset=[&](double T){
                return (Thumb?-.326*Stroke(T-.095):.656*Stroke(T))-.159*Stroke(T-.155);
            };
            double Last=Offset(1.42);
            for(double T=1.42;T<S;){
                const double Dt=FMath::Min(1./120.,S-T);T+=Dt;
                auto Rise=[T](double A,double Z){
                    const double F=FMath::Clamp((T-A)/(Z-A),0.,1.);return F*F*(3.-2.*F);
                };
                const double Force=Rise(1.42,1.94)*(1.-Rise(7.06,7.86));
                const double Now=Offset(T);
                const double Limit=Force*(Thumb?.068:.078);
                Shear=FMath::Clamp(Shear*FMath::Exp(-Dt*2.7)+Last-Now,-Limit,Limit);
                const double X=Stroke(T);
                Pressure=Force*((Thumb?.105:.117)+.017*FMath::Abs(X)+.012*X+.09*FMath::Abs(Shear));
                Recoil+=(Pressure-Recoil)*(1.-FMath::Exp(-Dt/(Pressure>Recoil?.049:.107)));
                Last=Now;
            }
        }
        const double Swell=.64*Pressure+.36*Recoil;
        const double Perfusion=FMath::Clamp((.34*Pressure+.66*Recoil)*7.1,0.,1.);
        const double CenterX=Thumb?-.084:-.123,CenterY=Thumb?-.125:.042;
        for(int j=0;j<B.P.Num();j++){
            const FVector P=B.P[j];
            if(k){
                FVector Q=Rotation.RotateVector(P);
                Q.X+=Left;
                Q.Y+=Along;
                // The pulp can spread and slide under the rigid nail. Carry
                // the contact centre with the bone as the digit rolls.
                const double Depth=Side*Q.Z;
                const double Flex=FMath::Clamp(1.-Depth/(Thumb?.661:.545),0.,1.);
                const double Near=Flex*Flex*(3.-2.*Flex);
                const double X=P.X-CenterX;
                const double Y=P.Y-CenterY+Side*Roll*(Thumb?.88:.705);
                const double R2=X*X*(Thumb?1.39:1.75)+Y*Y*(Thumb?1.92:2.68);
                const double Mobility=Near/(1.+R2*R2*.38);
                const double Stick=Mobility*Mobility;
                Q.X+=.54*Swell*X*Mobility+Shear*Stick;
                Q.Y+=(.79*Swell*Y+.102*Side*Shear)*Mobility;
                // Release the shoulders later than the skeleton. At rest
                // all motion and compression decay to zero.
                const double H=Depth-Pressure+(.26*(Recoil-Pressure)-.061*Swell*R2)*Mobility;
                Q.Z=Bend+Side*(Open+H);
                double Contact=0.;
                if(H<.31 && Q.X>-1.68 && Q.X<1.66){
                    int32 Corner=0;
                    const double Gap=Side*(Q.Z-Height(Q.X,Q.Y,Corner))-.005;
                    if(!Thumb){
                        const float Occlusion=float(FMath::Clamp(1.-FMath::Max(0.,Gap)/.235,0.,1.));
                        Coverage[Corner]=FMath::Max(Coverage[Corner],Occlusion);
                    }
                    const double Weight=FMath::Clamp((.182-Gap)/.304,0.,1.);
                    Contact=Weight*Weight*(3.-2.*Weight)*Grip;
                    // Compact C1 contact. Follow the actual vein triangles
                    // inside the patch and round the rim over 0.58 mm.
                    const double Width=.029;
                    const double Cap=FMath::Clamp(Width-Gap,0.,2.*Width);
                    Q.Z+=Side*(FMath::Max(-Gap-Width,0.)+Cap*Cap/(4.*Width));
                }
                B.Weights[j].A=static_cast<uint8>((Thumb?136:0)+FMath::RoundToInt(119.*Contact));
                B.Strain[j]=FVector2D(Perfusion,Shear*Stick);
                B.Moving[j]=Q;
                B.Rotated[j]=Rotation.RotateVector(B.N[j]);
                B.Turned[j].TangentX=Rotation.RotateVector(B.T[j].TangentX);
            }else{
                const double W=B.Weights[j].A/255.;
                const double Flutter=.044*FMath::Sin(S*3.1+.4*P.X)*(1.-W)*(1.-Ease(7.55,9.15));
                const double Tip=Bend+.062*Drag*P.Y;
                B.Moving[j]=P+FVector(.159*Drag*W,.044*Follow*Grip*W,Tip*W+Flutter);
                B.Rotated[j]=(B.N[j]-FVector(Tip*(B.Weights[j].R-128)/344.,
                    Tip*(B.Weights[j].G-128)/344.+.062*Drag*W,0)).GetSafeNormal();
            }
        }
        if(k){
            // Rebuild the tangent frame from the loaded surface. The distal
            // cap and the rigid plate retain the authored rest frame.
            constexpr int32 Ring=241;
            for(int32 j=Ring;j<B.P.Num()-Ring;++j){
                if(Side*B.P[j].Z>.82 || B.Weights[j].R>0)continue;
                const int32 Col=j%Ring;
                const FVector Across=B.Moving[Col==Ring-1?j-Ring+2:j+1]-B.Moving[Col==0?j+Ring-2:j-1];
                const FVector Down=B.Moving[j+Ring]-B.Moving[j-Ring];
                const FVector N=FVector::CrossProduct(Across,Down)*Side;
                if(N.SizeSquared()>1.e-19){
                    B.Rotated[j]=N.GetSafeNormal(1.e-19);
                    B.Turned[j].TangentX=Across.GetSafeNormal(1.e-19);
                }
            }
            Mesh->UpdateMeshSection(0,B.Moving,B.Rotated,{},B.Strain,{},{},B.Weights,B.Turned);
        }
    }
    auto& Blade=LeafParts[0];
    TArray<float> Across;
    Across.Init(0.f,Coverage.Num());
    // ~0.46 mm per column, 0.59 mm per row. Only the small area around
    // the pinch can receive this secondary contact shadow.
    constexpr int32 X0=2,X1=87,Y0=151,Y1=253;
    for(int32 Row=Y0-3;Row<Y1+3;++Row){
        for(int32 Col=X0;Col<X1;++Col){
            const int32 At=Row*Columns+Col;
            Across[At]=(Coverage[At-2]+4.f*Coverage[At-1]+6.f*Coverage[At]+4.f*Coverage[At+1]+Coverage[At+2])*.0625f;
        }
    }
    for(int32 Row=Y0;Row<Y1;++Row){
        for(int32 Col=X0;Col<X1;++Col){
            const int32 At=Row*Columns+Col;
            const float Contact=(Across[At-2*Columns]+4.f*Across[At-Columns]+6.f*Across[At]+
                                 4.f*Across[At+Columns]+Across[At+2*Columns])*.0625f;
            Blade.Weights[At].B=uint8(FMath::RoundToInt(255.f*Contact));
        }
    }
    if(auto* LeafMesh=Blade.Mesh.Get()){
        LeafMesh->UpdateMeshSection(0,Blade.Moving,Blade.Rotated,{},Blade.Weights,Blade.Turned);
    }
    const double Push=Ease(.14,7.46), Macro=Ease(6.65,9.39);
    const FVector Aim(-.32+.57*Push+.905*Macro+.237*Slide*Grip,-.19-.097*Push+.53*Macro,
        Bend+.171*(1.-Macro)+.17*(1.-Reach));
    const double Dist=32.-11.*Push-2.6*Macro;
    const FVector Dir=FVector(-.23+.173*Push,-1.,.51+.204*Push+.872*Macro).GetSafeNormal();
    const double Width=7.15*FMath::Exp(-.972*Push-.655*Macro);
    auto* C=Eye->GetCameraComponent();
    C->SetFieldOfView(FMath::RadiansToDegrees(2.*FMath::Atan(.5*Width/Dist)));
    auto& PP=C->PostProcessSettings;
    PP.bOverride_DepthOfFieldFocalDistance=true;PP.DepthOfFieldFocalDistance=Dist-.32*(1.-Macro);
    PP.bOverride_DepthOfFieldFstop=true;PP.DepthOfFieldFstop=float(12.5+3.*Push-4.*Macro);
    PP.bOverride_DepthOfFieldMinFstop=true;PP.DepthOfFieldMinFstop=1.8f;
    PP.bOverride_DepthOfFieldSensorWidth=true;PP.DepthOfFieldSensorWidth=float(Width/Dist*(30.-5.*Push));
    const FVector Lens=Origin+Facing.RotateVector(Aim+Dir*Dist);
    const FQuat Rotation=Facing.Quaternion()*(-Dir).Rotation().Quaternion();
    if(AtShrub){
        // Move all the way from the saved standing view. Keep the cropped
        // finger meshes out of the wide shot until the lens reaches the leaf.
        const double Enter=FMath::SmoothStep(0.,.97,TouchAge);
        const double Back=FMath::SmoothStep(11.71,12.65,TouchAge);
        const double T=Enter*(1.-Back);
        const double Show=FMath::SmoothStep(.82,1.26,TouchAge)*(1.-Back);
        if(Show<1.){
            for(int32 k=1;k<3;++k)if(auto* Hand=LeafParts[k].Mesh.Get()){
                Hand->SetVisibility(Show>0. && Back<=0.);
                Hand->SetWorldLocation(Origin+Facing.RotateVector(FVector(-6.*(1.-Show),0.,(k==1?3.:-3.)*(1.-Show))));
            }
        }
        C->SetFieldOfView(FMath::Lerp(71.f,C->FieldOfView,float(T)));
        const FVector Loc=FMath::Lerp(Pos,Lens,T);
        C->PostProcessSettings.DepthOfFieldFocalDistance=FMath::Lerp(float((Pos-Origin).Size()),C->PostProcessSettings.DepthOfFieldFocalDistance,float(T));
        Eye->SetActorLocationAndRotation(Loc,FQuat::Slerp(Look.Quaternion(),Rotation,T));
    }else{
        Eye->SetActorLocationAndRotation(Origin+Aim+Dir*Dist,(-Dir).Rotation());
    }
}
