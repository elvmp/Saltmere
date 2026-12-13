#include "HarborMode.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/WorldSettings.h"
#include "Engine/World.h"
#include "Engine/GameViewportClient.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Materials/MaterialInterface.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/PlanarReflectionComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "ProceduralMeshComponent.h"
#include "Misc/FileHelper.h"
#include "Misc/App.h"
#include "HAL/FileManager.h"
#include "Serialization/MemoryReader.h"
#include "UnrealClient.h"
#include "PipelineStateCache.h"
#include "RenderUtils.h"
#include "ShowFlags.h"
#include "Async/Async.h"
#include "ImageCore.h"
#include "ImageUtils.h"

ACoastScene::ACoastScene()
{
    auto* Root=CreateDefaultSubobject<USceneComponent>(TEXT("Port"));
    Root->SetMobility(EComponentMobility::Static);
    SetRootComponent(Root);
}

void ACoastScene::OnConstruction(const FTransform& Transform)
{
    Super::OnConstruction(Transform);
    RebuildCoast();
}

void ACoastScene::RebuildCoast()
{
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectContentDir()/TEXT("Layout/coast.bin"))))return;
    TArray<USceneComponent*> Old;
    Fleet=nullptr;
    Boats=nullptr;
    Berths.Reset();
    BoatLayers.Reset();
    Waterlines.Reset();
    Residents.Reset();
    WindMaterials.Reset();
    Flock.Reset();
    LastPose=-1.;
    Sea=nullptr;
    Moorings.Reset();
    GetRootComponent()->GetChildrenComponents(false,Old);
    for(auto* C:Old)C->DestroyComponent();
    FMemoryReader File(Bytes);
    auto I=[&](){int32 N=0;File<<N;return N;};
    auto F=[&](){float X=0;File<<X;return X;};
    auto V=[&](){const float X=F(),Y=F(),Z=F();return FVector(X,Y,Z);};
    auto S=[&](){ANSICHAR A[49]={};File.Serialize(A,48);return FString(UTF8_TO_TCHAR(A));};
    auto Add=[&](USceneComponent* C){
        C->CreationMethod=EComponentCreationMethod::UserConstructionScript;
        C->SetupAttachment(GetRootComponent());
        C->RegisterComponent();
    };
    if(I()!=35027)return;
    const int32 Sections=I();
    UProceduralMeshComponent* Water=nullptr;
    for(int k=0;k<Sections&&!File.IsError();k++){
        const FString Name=S();
        const int32 Count=I(),N=I(),Solid=I();
        if(Count<0||Count>4000000||N<0||N>12000000)return;
        TArray<FVector> P,Normals;TArray<FVector2D> UV;
        TArray<FProcMeshTangent> T;TArray<int32> Idx;TArray<FColor> Colors;
        P.Reserve(Count);UV.Reserve(Count);T.Reserve(Count);Colors.Reserve(Count);Normals.Reserve(Count);
        for(int j=0;j<Count;j++){
            P.Add(100.*V());Normals.Add(V());T.Emplace(V(),false);
            const float X=F(),Y=F();UV.Emplace(X,Y);
            uint8 R=0,G=0,B=0,A=0;File<<R<<G<<B<<A;Colors.Emplace(R,G,B,A);
        }
        Idx.SetNumUninitialized(N);File.Serialize(Idx.GetData(),N*4);
        if(File.IsError())return;
        auto* Mesh=NewObject<UProceduralMeshComponent>(this);
        const bool Person=Name.StartsWith(TEXT("Person_"));
        const bool Groom=Name.StartsWith(TEXT("Locks_"));
        const bool Portrait=Name==TEXT("Portrait");
        const bool Flying=Name.StartsWith(TEXT("Gull_"));
        const bool Tender=Name.StartsWith(TEXT("Skiff_"));
        Mesh->SetMobility(Person||Groom||Portrait||Flying||Tender?EComponentMobility::Movable:EComponentMobility::Static);
        Mesh->SetCollisionEnabled(Solid?ECollisionEnabled::QueryOnly:ECollisionEnabled::NoCollision);
        Mesh->SetCollisionResponseToAllChannels(ECR_Block);
        Mesh->bUseComplexAsSimpleCollision=true;
        if(Name==TEXT("Tide")||Name==TEXT("Estuary")||Name==TEXT("Sea"))Water=Mesh;
        Mesh->SetCastShadow(Mesh!=Water&&Name!=TEXT("Glow"));
        Mesh->CreateMeshSection(0,P,Idx,Normals,UV,Colors,T,Solid!=0);
        FString AssetName=TEXT("M_")+Name;
        if(Portrait && Residents.Num()>0)Residents.Last().Portrait=Mesh;
        if(Tender){
            // Each boat's hull, fastenings and loose equipment share one local frame.
            int32 Slot=FCString::Atoi(*Name.Mid(6,1));
            BoatLayers.Add(FBoatLayer{Slot,Mesh});
            AssetName=TEXT("M_")+Name.Mid(8);
        }
        if(Flying){
            AssetName=TEXT("M_Plain");
            FSeabird& Bird=Flock.AddDefaulted_GetRef();
            Bird.Mesh=Mesh;
            Bird.Rest=MoveTemp(P);Bird.Normals=MoveTemp(Normals);
            Bird.Positions=Bird.Rest;Bird.Directions=Bird.Normals;
        }
        if(Groom && Residents.Num()>0){
            // Written immediately after its owner, in the same rest frame.
            FPortResident& Life=Residents.Last();
            Life.Locks=Mesh;
            Life.Hair=Life.Roots=MoveTemp(P);
            Life.HairNormals=Life.HairRestNormals=MoveTemp(Normals);
            Life.Fibre=Life.FibreRest=MoveTemp(T);
            for(const auto& C:Colors)Life.Freedom.Add(C.A/255.f);
            AssetName=TEXT("M_Locks");
        }
        if(Person){
            AssetName=TEXT("MI_Coast_")+Name.Mid(7).LeftChop(2);
            FPortResident& Life=Residents.AddDefaulted_GetRef();
            Life.Mesh=Mesh;
            Life.LongCoat=!Name.Contains(TEXT("fisher"));
            const FBox Bounds(P);
            Life.Feet=Bounds.GetCenter();
            Life.Feet.Z=Bounds.Min.Z;
            Life.Height=Bounds.GetSize().Z;
            Life.Forward=FRotator(0.,Colors[0].A*360./255.,0.).Vector();
            Life.Rest=MoveTemp(P); Life.RestNormals=MoveTemp(Normals);
            Life.RestTangents=MoveTemp(T); Life.Weights=MoveTemp(Colors);
            Life.Positions=Life.Rest;Life.Directions=Life.RestNormals;
            Life.Tangents=Life.RestTangents;
        }
        const FString Path=TEXT("/Game/Coast/")+AssetName+TEXT(".")+AssetName;
        if(auto* M=LoadObject<UMaterialInterface>(nullptr,*Path))Mesh->SetMaterial(0,M);
        else UE_LOG(LogTemp,Error,TEXT("Missing surface material %s"),*Path);
        if(Mesh==Water && GetWorld()->IsGameWorld())
            Sea=Mesh->CreateDynamicMaterialInstance(0);
        if((Name==TEXT("Frond")||Name==TEXT("Canvas")||Name==TEXT("Blossom")) && GetWorld()->IsGameWorld()){
            if(auto* AirMat=Mesh->CreateDynamicMaterialInstance(0))WindMaterials.Add(AirMat);
            Mesh->SetBoundsScale(1.13f);
        }
        Add(Mesh);
    }
    const int32 Groups=I();
    for(int k=0;k<Groups&&!File.IsError();k++){
        const FString Name=S(),Path=TEXT("/Game/Coast/SM_")+Name+TEXT(".SM_")+Name;
        const int32 Count=I();
        if(Count<0||Count>20000)return;
        if(Name==TEXT("Berths")){
            for(int j=0;j<Count;j++){
                const FVector Place=100.*V(),Dims=V();
                const double Angle=F();
                Berths.Emplace(FRotator(0.,Angle,0.),Place);
                Waterlines.Add(Dims*.30);
            }
            continue;
        }
        auto* Inst=NewObject<UInstancedStaticMeshComponent>(this);
        if(Name==TEXT("ship_pinnace")||Name==TEXT("hi_ship_pinnace")) Fleet=Inst;
        if(Name==TEXT("dock_skiff")) Boats=Inst;
        Inst->SetMobility((Inst==Fleet||Inst==Boats)?EComponentMobility::Movable:EComponentMobility::Static);
        Inst->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        auto* Asset=LoadObject<UStaticMesh>(nullptr,*Path);
        if(Asset)Inst->SetStaticMesh(Asset);
        else UE_LOG(LogTemp,Error,TEXT("Missing coast mesh %s"),*Name);
        for(int j=0;j<Count;j++){
            const FVector Place=100.*V(),Dims=100.*V();
            float Yaw=F();
            if(!Asset)continue;
            const auto Extent=Asset->GetBounds().BoxExtent;
            const auto Center=Asset->GetBounds().Origin;
            const bool Swap=(Extent.X>Extent.Y)!=(Dims.X>Dims.Y);
            if(Swap)Yaw+=90;
            const FVector Size=Swap?FVector(Dims.Y,Dims.X,Dims.Z):Dims;
            const FVector Scale=Size/(2.*FVector(Extent).ComponentMax(FVector(.01)));
            const FRotator R(0,Yaw,0);
            const FVector Pivot(Center.X,Center.Y,Center.Z-Extent.Z);
            const FTransform Instance(R,Place-R.RotateVector(Pivot*Scale),Scale);
            Inst->AddInstance(Instance);
            if(Inst==Fleet)Moorings.Add(Instance);
            if(Inst==Boats)Berths.Add(Instance);
        }
        if(Asset && GetWorld()->IsGameWorld()){
            for(int32 Slot=0;Slot<Inst->GetNumMaterials();++Slot){
                auto* Surface=Inst->GetMaterial(Slot);
                if(!Surface)continue;
                const FString Label=Surface->GetName();
                if((Inst==Fleet && Label.EndsWith(TEXT("_sails")))||Label.Contains(TEXT("shrub_02"))||
                    Label.Contains(TEXT("fern_02"))||Label.EndsWith(TEXT("_leaves"))){
                    if(auto* AirMat=Inst->CreateDynamicMaterialInstance(Slot))WindMaterials.Add(AirMat);
                    Inst->SetBoundsScale(1.08f);
                }
            }
        }
        if(Asset)Add(Inst);
    }
    const int Lights=I();
    for(int j=0;j<Lights&&!File.IsError();j++){
        auto* Lamp=NewObject<UPointLightComponent>(this);
        Lamp->SetMobility(EComponentMobility::Movable);
        Lamp->SetRelativeLocation(V()*100.);
        // Negative radius marks a broad, cool patch of indirect skylight
        // from the canvas above a stall, independent of the lanterns.
        const float Intensity=F(),Range=F()*100.f;
        const bool Bounce=Range<0.f;
        Lamp->SetLightColor(Bounce?FLinearColor(.73f,.851f,1.f):FLinearColor(1.f,.385f,.1f));
        Lamp->SetIntensity(Intensity);Lamp->SetAttenuationRadius(FMath::Abs(Range));
        Lamp->SetCastShadows(false);Lamp->SetSourceRadius(Bounce?34.f:9.f);Add(Lamp);
    }
    auto* Sky=NewObject<USkyAtmosphereComponent>(this);
    Add(Sky);
    auto* Sun=NewObject<UDirectionalLightComponent>(this);
    Sun->SetMobility(EComponentMobility::Movable);
    Sun->SetAtmosphereSunLight(true);
    Sun->SetRelativeRotation(FRotator(-21,-67,0));
    Sun->SetLightColor(FLinearColor(1,.855f,.7f));Sun->SetIntensity(6.4f);
    Sun->SetLightSourceAngle(1.38f);
    Sun->ContactShadowLength=.035f;
    if(FParse::Param(FCommandLine::Get(),TEXT("SunDXR"))){
        Sun->SetCastRaytracedShadows(ECastRayTracedShadow::Enabled);
        UE_LOG(LogTemp,Display,TEXT("SALTMERE requested ray-traced sunlight"));
    }
    Sun->SetDynamicShadowDistanceMovableLight(28000);Add(Sun);
    auto* Air=NewObject<UExponentialHeightFogComponent>(this);
    Air->SetFogDensity(.034f);Air->SetFogHeightFalloff(.22f);
    Air->SetFogInscatteringColor(FLinearColor(.385f,.475f,.57f));
    Air->SetVolumetricFog(true);
    Air->SetVolumetricFogDistance(18500.f);
    Air->SetVolumetricFogScatteringDistribution(.55f);Add(Air);
    auto* Clouds=NewObject<UVolumetricCloudComponent>(this);
    auto* CloudMat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst.m_SimpleVolumetricCloud_Inst"));
    if(CloudMat){Clouds->SetMaterial(CloudMat);Add(Clouds);}
    auto* Fill=NewObject<USkyLightComponent>(this);
    Fill->SetMobility(EComponentMobility::Movable);
    Fill->SetRealTimeCapture(true);Fill->SetIntensity(1.09f);Add(Fill);
    if(Water&&!IsRunningCommandlet()&&!FParse::Param(FCommandLine::Get(),TEXT("LightWater"))){
        auto* Reflect=NewObject<UPlanarReflectionComponent>(this);
        Reflect->SetRelativeLocation(FVector(0,3200,-134));
        Reflect->SetRelativeScale3D(FVector(200.,120.,1.));
        Reflect->DistanceFromPlaneFadeoutStart=12.f;
        Reflect->DistanceFromPlaneFadeoutEnd=45.f;
        Reflect->NormalDistortionStrength=305.f;
        Reflect->PrefilterRoughness=.023f;
        Reflect->ScreenPercentage=56;
        Reflect->ExtraFOV=3;
        Reflect->bShowPreviewPlane=false;
        Reflect->HiddenComponents.Add(Water);
        Add(Reflect);
    }
    BobBoats(4.25);
    int32 Grooms=0;
    for(const auto& R:Residents)if(R.Locks.IsValid())++Grooms;
    if(GetWorld()->IsGameWorld())UE_LOG(LogTemp,Display,TEXT("SALTMERE wind: %d material slots, %d grooms"),WindMaterials.Num(),Grooms);
    FlyOverBay(4.25);
    UE_LOG(LogTemp,Display,TEXT("SALTMERE: %d surfaces, %d model groups, %d lamps, %d residents and %d flying gulls"),Sections,Groups,Lights,Residents.Num(),Flock.Num());
}

// Match the seven gravity waves in tools/water.py. Average the long waves
// across the hull, excluding its own wake and fine normal-map ripples.
static double HarborSwell(FVector P,double Time)
{
    const double Shoal=1.-FMath::SmoothStep(4.5,26.,P.Y);
    P.Y-=2.8*Shoal;
    double Height=0.,K=.51,Amp=.101*(1.-.46*Shoal);
    for(int j=0;j<7;j++){
        const double Angle=-1.42+.86*FMath::Sin(2.4*j)+.17*j;
        const double Travel=(P.X*FMath::Cos(Angle)+P.Y*FMath::Sin(Angle))*K;
        Height+=Amp*FMath::Sin(Travel-FMath::Sqrt(9.81*K)*Time+4.384*j);
        K*=1.47;
        Amp*=.64;
    }
    return Height;
}

void ACoastScene::AnimateResidents(double Time)
{
    if(Time>=LastPose && Time-LastPose<1./60.-.00001)return;
    LastPose=Time;
    for(int32 i=0;i<Residents.Num();i++){
        auto& R=Residents[i];
        auto* Mesh=R.Mesh.Get();
        if(!Mesh)continue;
        const double T=Time+7.13*i;
        const FVector Across=FVector::CrossProduct(FVector::UpVector,R.Forward);
        const FVector Hips=R.Feet+FVector(0,0,.49*R.Height);
        const FVector Neck=R.Feet+FVector(0,0,.836*R.Height);
        const double Breath=FMath::Sin(T*1.72+.21*FMath::Sin(T*.38));
        const double Gaze=.26*FMath::Sin(.73*T)+.102*FMath::Sin(1.63*T);
        const FQuat Look=FQuat(FVector::UpVector,Gaze)*FQuat(Across,.064*FMath::Sin(1.17*T)+.035);
        const FQuat Turn=FQuat(FVector::UpVector,.24*Gaze)*FQuat(Across,.017*Breath);
        const FVector Shift=Across*(1.9*FMath::Sin(.88*T))+R.Forward*(.85*FMath::Sin(T*.57));
        // Gusts travel down the waterfront and inland. Match tools/breeze.py.
        const FVector Wind(.827,-.562,0.);
        const double Phase=Time-.00165*FVector::DotProduct(R.Feet,Wind);
        const double Gust=.58+.25*FMath::Sin(1.72*Phase)+.16*FMath::Sin(3.41*Phase+.7);
        const double Lull=FMath::Sin(5.1*Phase+.78*i);
        for(int32 j=0;j<R.Rest.Num();j++){
            const FColor W=R.Weights[j];
            const double Body=W.R/255., Head=W.G/255., Foot=W.B/255.;
            FVector P=R.Rest[j],N=R.RestNormals[j],X=R.RestTangents[j].TangentX;
            const double Height=(P.Z-R.Feet.Z)/R.Height;
            const double Radius=FVector::DistSquared2D(P,R.Feet);
            const double Skirt=R.LongCoat?FMath::SmoothStep(42.,185.,Radius)*FMath::SmoothStep(.025,.069,Height)*(1.-FMath::SmoothStep(.08,.47,Height)):0.;
            const double Sleeve=FMath::SmoothStep(410.,1030.,Radius)*FMath::SmoothStep(.42,.55,Height)*(1.-FMath::SmoothStep(.58,.745,Height));
            const double Loose=Skirt+.41*Sleeve;
            if(Loose>.0001){
                const double Ripple=FMath::Sin(7.5*Phase+Height*23.-.14*FVector::DotProduct(Across,P-R.Feet));
                P+=Wind*((4.2+.67*Lull)*Gust*Loose)+N*(.91*Ripple*Gust*Loose);
                P.Z+=.82*Loose*Gust*(1.+Ripple);
                N=(N+Across*(.116*Loose*Gust*Ripple)).GetSafeNormal();
            }
            if(Head>0.){
                P=FMath::Lerp(P,Neck+Look.RotateVector(P-Neck),Head);
                N=FMath::Lerp(N,Look.RotateVector(N),Head);
                X=FMath::Lerp(X,Look.RotateVector(X),Head);
            }
            if(Body>0.){
                P=FMath::Lerp(P,Hips+Turn.RotateVector(P-Hips),Body);
                N=FMath::Lerp(N,Turn.RotateVector(N),Body);
                X=FMath::Lerp(X,Turn.RotateVector(X),Body);
            }
            R.Positions[j]=P+Shift*Foot+FVector(0,0,.36*Breath*Body);
            R.Directions[j]=N;
            R.Tangents[j].TangentX=X;
        }
        Mesh->UpdateMeshSection(0,R.Positions,R.Directions,{},{},R.Tangents);
        if(auto* Face=R.Portrait.Get()){
            const FVector Pivot=Hips+Turn.RotateVector(Neck-Hips)+Shift+FVector(0,0,.36*Breath);
            Face->SetRelativeLocationAndRotation(Pivot-(Turn*Look).RotateVector(Neck),Turn*Look);
        }
        if(auto* Strands=R.Locks.Get()){
            const FQuat HeadTurn=Turn*Look;
            for(int32 j=0;j<R.Roots.Num();++j){
                const double Free=R.Freedom[j];
                const FVector Local=R.Roots[j]-Neck;
                const double Flutter=FMath::Sin(9.*Phase-.46*Local.Y-4.3*Free);
                const FVector Drag=Wind*(Free*(4.4+.84*Lull)*Gust)+FVector(0,0,Free*Gust*(.94+.9*Flutter));
                R.Hair[j]=Hips+Turn.RotateVector(Neck-Hips)+HeadTurn.RotateVector(Local)+Shift+FVector(0,0,.36*Breath)+Drag;
                R.HairNormals[j]=HeadTurn.RotateVector(R.HairRestNormals[j]);
                R.Fibre[j].TangentX=HeadTurn.RotateVector(R.FibreRest[j].TangentX);
            }
            Strands->UpdateMeshSection(0,R.Hair,R.HairNormals,{},{},R.Fibre);
        }
    }
}

void ACoastScene::FlyOverBay(double Time)
{
    for(int32 i=0;i<Flock.Num();i++){
        auto& B=Flock[i];
        auto* Mesh=B.Mesh.Get();
        if(!Mesh)continue;
        const double Radius=14.+2.7*i;
        const double Rate=(6.1+.23*i)/Radius;
        const double Phase=Rate*(Time-4.25)+i*.47-1.82;
        const double Alt=8.91+1.23*i+1.47*FMath::Sin(2.*Phase+.4*i);
        const FVector Centre(14.+Radius*FMath::Cos(Phase),32.+Radius*FMath::Sin(Phase),Alt);
        const double Bank=FMath::Atan(Rate*Rate*Radius/9.81);
        const double Stroke=Time*(16.7+i*.41)+2.32*i;
        const double Beat=FMath::SmoothStep(.05,.70,FMath::Sin(.82*Time+1.93*i));
        const double Lift=.24+Beat*.49*FMath::Sin(Stroke);
        const double Tip=-.14+Beat*.41*FMath::Sin(Stroke-.91);
        Mesh->SetRelativeLocationAndRotation(100.*Centre,FRotator(5.3*FMath::Cos(2.*Phase),90.+FMath::RadiansToDegrees(Phase),FMath::RadiansToDegrees(Bank)));
        for(int32 j=0;j<B.Rest.Num();j++){
            FVector P=B.Rest[j],N=B.Normals[j];
            const double Sign=P.Y>0.?1.:-1.;
            if(FMath::Abs(P.Y)>6.){
                const double Reach=FMath::Abs(P.Y)-6.;
                const double Inner=FMath::Min(Reach,31.);
                P.Y=Sign*(6.+Inner*FMath::Cos(Lift)+(Reach-Inner)*FMath::Cos(Tip));
                P.Z+=Inner*FMath::Sin(Lift)+(Reach-Inner)*FMath::Sin(Tip);
                N=FQuat(FVector::ForwardVector,Sign*(Reach>31.?Tip:Lift)).RotateVector(N);
            }
            B.Positions[j]=P; B.Directions[j]=N;
        }
        Mesh->UpdateMeshSection(0,B.Positions,B.Directions,{},{},{});
    }
}

void ACoastScene::BobBoats(double Time)
{
    for(int32 i=0;i<Berths.Num();i++){
        FTransform Pose=Berths[i];
        FVector C=Pose.GetLocation()*.01;
        // Use the rotated hull's own waterline footprint, including any import-axis swap.
        const FVector Span=Boats?FVector(Boats->GetStaticMesh()->GetBounds().BoxExtent)*Pose.GetScale3D()*.006:Waterlines[i];
        const FVector X=Pose.GetRotation().GetAxisX()*Span.X;
        const FVector Y=Pose.GetRotation().GetAxisY()*Span.Y;
        const double Pitch=FMath::RadiansToDegrees(FMath::Atan2(HarborSwell(C+X,Time)-HarborSwell(C-X,Time),2.*Span.X));
        const double Roll=FMath::RadiansToDegrees(FMath::Atan2(HarborSwell(C-Y,Time)-HarborSwell(C+Y,Time),2.*Span.Y));
        C.Z+=HarborSwell(C,Time)*.84;
        C.Y+=.058*FMath::Sin(.59*Time+2.7*i);
        Pose.SetLocation(C*100.);
        Pose.SetRotation(Pose.GetRotation()*FRotator(Pitch*.86,1.35*FMath::Sin(.46*Time+i),Roll*.74).Quaternion());
        if(Sea&&!Boats){
            // Same frame as the rendered planks. The material reconstructs
            // the hull cross section at each displaced water fragment.
            const FVector Side=Pose.GetRotation().GetAxisX(),Along=Pose.GetRotation().GetAxisY();
            Sea->SetVectorParameterValue(FName(*FString::Printf(TEXT("Dinghy%d"),i)),
                FLinearColor(float(C.Z),float(Side.Z),float(Along.Z),1.f));
        }
        if(Boats)Boats->UpdateInstanceTransform(i,Pose,false,i==Berths.Num()-1,false);
        for(const auto& Part:BoatLayers)
            if(Part.Index==i && Part.Mesh.IsValid())Part.Mesh->SetRelativeTransform(Pose);
    }
}

void ACoastScene::Tide(double Time)
{
    for(const auto& M:WindMaterials)if(M)M->SetScalarParameterValue(TEXT("GustTime"),float(Time));
    AnimateResidents(Time);
    FlyOverBay(Time);
    BobBoats(Time);
    if(!Sea || !Fleet || Moorings.Num()<5)return;
    Sea->SetScalarParameterValue(TEXT("SeaClock"),float(Time));
    for(int32 i=0;i<Moorings.Num();i++){
        auto Pose=Moorings[i];
        auto Location=Pose.GetLocation();
        const double A=Time*.033-2.08;
        const double B=Time*.017-1.42;
        if(i==1||i==4){
            const double Phi=i==1?A:B, Radius=i==1?58.:99., Width=i==1?27.:39.;
            const double X=Radius*FMath::Cos(Phi), Y=(i==1?86.:211.)+Width*FMath::Sin(Phi);
            const double Yaw=FMath::Atan2(Width*FMath::Cos(Phi),-Radius*FMath::Sin(Phi));
            Location.X=100*X; Location.Y=100*Y;
            // The pinnace bowsprit extends along local +Y in the imported mesh.
            Pose.SetRotation(FRotator(0,FMath::RadiansToDegrees(Yaw)-90.,0).Quaternion());
            Sea->SetVectorParameterValue(i==1?TEXT("Ferry"):TEXT("OuterShip"),FLinearColor(X,Y,Yaw,1));
        }
        // The hull is narrow along X. Longer keels damp the shorter waves.
        const double Beam=1.65, Keel=i==0?6.1:4.7;
        const FVector C=Location*.01;
        const FVector X=Pose.GetRotation().GetAxisX()*Beam;
        const FVector Y=Pose.GetRotation().GetAxisY()*Keel;
        const double Port=HarborSwell(C+X,Time),Starboard=HarborSwell(C-X,Time);
        const double Bow=HarborSwell(C+Y,Time),Stern=HarborSwell(C-Y,Time);
        const double Center=HarborSwell(C,Time);
        const double Pitch=FMath::RadiansToDegrees(FMath::Atan2(Port-Starboard,2.*Beam))*.48;
        const double Roll=FMath::RadiansToDegrees(FMath::Atan2(Stern-Bow,2.*Keel))*.72;
        Location.Z+=100.*(Center*2.+Port+Starboard+Bow+Stern)/6.;
        if(i==1)Location.Z+=39.; // leave freeboard on the smaller sailing ship
        Pose.SetLocation(Location);
        Pose.SetRotation(Pose.GetRotation()*FRotator(Pitch,0,Roll).Quaternion());
        Fleet->UpdateInstanceTransform(i,Pose,false,i==Moorings.Num()-1,false);
    }
}

AHarborMode::AHarborMode()
{
    DefaultPawnClass=nullptr;
    HUDClass=AReachHUD::StaticClass();
    PrimaryActorTick.bCanEverTick=true;
}
void AHarborMode::BeginPlay()
{
    Super::BeginPlay();
    if(IsRunningCommandlet()||!GetWorld()->GetGameViewport())return;
    TActorIterator<ACoastScene> Port(GetWorld());
    Coast=Port?*Port:GetWorld()->SpawnActor<ACoastScene>();
    if(Coast&&!Coast->FindComponentByClass<UProceduralMeshComponent>())Coast->RebuildCoast();
    if(Coast)Coast->Tide(0.);
    auto* PC=GetWorld()->GetFirstPlayerController();
    if(!PC)return;
    PC->bAutoManageActiveCameraTarget=false;
    Eye=GetWorld()->SpawnActor<ACameraActor>();
    Eye->GetCameraComponent()->bConstrainAspectRatio=false;
    Eye->GetCameraComponent()->SetFieldOfView(71);
    auto& PP=Eye->GetCameraComponent()->PostProcessSettings;
    PP.bOverride_VignetteIntensity=true;PP.VignetteIntensity=.29f;
    PP.bOverride_BloomIntensity=true;PP.BloomIntensity=.27f;
    // Let sky fill read cooler in shade and keep direct sun warm.
    PP.bOverride_ColorSaturation=true;PP.ColorSaturation=FVector4(.96,1.,1.,.945);
    PP.bOverride_ColorContrast=true;PP.ColorContrast=FVector4(1.,1.,1.,1.055);
    PP.bOverride_ColorGainShadows=true;PP.ColorGainShadows=FVector4(.81,1.016,1.19,1.);
    PP.bOverride_ColorGammaShadows=true;PP.ColorGammaShadows=FVector4(1.,1.033,1.052,1.);
    PP.bOverride_ColorGainMidtones=true;PP.ColorGainMidtones=FVector4(.935,1.009,1.091,1.);
    PP.bOverride_ColorGainHighlights=true;PP.ColorGainHighlights=FVector4(1.017,1.,.945,1.);
    PP.bOverride_FilmShoulder=true;PP.FilmShoulder=.285f;
    PP.bOverride_AmbientOcclusionIntensity=true;PP.AmbientOcclusionIntensity=1.0f;
    PP.bOverride_ScreenSpaceReflectionQuality=true;PP.ScreenSpaceReflectionQuality=90.f;
    PC->SetViewTarget(Eye);PC->bShowMouseCursor=false;
    View(0);
    FParse::Value(FCommandLine::Get(),TEXT("CoastSamples="),Samples);
    Samples=FMath::Clamp(Samples,4,512);
    if(FParse::Value(FCommandLine::Get(),TEXT("LeafStudy="),InspectLeaf)){
        LeafStudy=true;
        ReferenceFrame=0;
        if(Coast)Coast->Tide(4.25);
        LeafFrame(InspectLeaf);
        if(FParse::Param(FCommandLine::Get(),TEXT("LeafTrace")))SetReference(true);
    }else if(FParse::Param(FCommandLine::Get(),TEXT("LeafFilm"))){
        FApp::SetFixedDeltaTime(1./24.);
        FApp::SetUseFixedTimeStep(true);
        LeafFilm=true;
        Frame=0;
        IFileManager::Get().MakeDirectory(*(FPaths::ProjectSavedDir()/TEXT("LeafFilm")),true);
    }else if(FParse::Value(FCommandLine::Get(),TEXT("PathStudy="),ReferenceView)){
        ReferenceView=FMath::Clamp(ReferenceView,1,11);
        View(ReferenceView-1);
        ReferenceFrame=0;
        if(Coast)Coast->Tide(4.25);
        SetReference(true);
    }else if(FParse::Param(FCommandLine::Get(),TEXT("CoastFilm"))||FParse::Param(FCommandLine::Get(),TEXT("SeaFilm"))||FParse::Param(FCommandLine::Get(),TEXT("WindFilm"))){
        WindFilm=FParse::Param(FCommandLine::Get(),TEXT("WindFilm"));
        SeaFilm=FParse::Param(FCommandLine::Get(),TEXT("SeaFilm"));
        FApp::SetFixedDeltaTime(1./24.);
        FApp::SetUseFixedTimeStep(true);
        IFileManager::Get().MakeDirectory(*(FPaths::ProjectSavedDir()/(WindFilm?TEXT("WindFilm"):SeaFilm?TEXT("SeaFilm"):TEXT("Film"))),true);
        Frame=0;
    }else if(FParse::Param(FCommandLine::Get(),TEXT("CoastCompare"))||FParse::Param(FCommandLine::Get(),TEXT("CraftCompare"))||FParse::Param(FCommandLine::Get(),TEXT("PortraitCompare"))){
        Compare=true;
        PortraitView=FParse::Param(FCommandLine::Get(),TEXT("PortraitCompare"));
        DetailViews=FParse::Param(FCommandLine::Get(),TEXT("CraftCompare"));
        Shot=0;
        FApp::SetFixedDeltaTime(1./30.);
        FApp::SetUseFixedTimeStep(true);
        GetWorld()->GetWorldSettings()->SetTimeDilation(.0001f);
        if(Coast)Coast->Tide(4.25);
        if(FParse::Param(FCommandLine::Get(),TEXT("TraceCompare"))){
            SetReference(true);
            if(!Reference){FPlatformMisc::RequestExit(false);return;}
        }
        UE_LOG(LogTemp,Display,TEXT("SALTMERE compare v1 lens 71 sun -21 -67 sea 4.25"));
    }else if(FParse::Param(FCommandLine::Get(),TEXT("CoastTour"))){
        Shot=0;Due=FPlatformTime::Seconds()+6;
    }else{
        Interactive=PrepareReach();
        DemoFilm=FParse::Param(FCommandLine::Get(),TEXT("ReachFilm"));
        if(DemoFilm||FParse::Param(FCommandLine::Get(),TEXT("ReachTest"))){
            if(!Interactive){FPlatformMisc::RequestExitWithStatus(false,1);return;}
            FApp::SetFixedDeltaTime(1./24.);
            FApp::SetUseFixedTimeStep(true);
            IFileManager::Get().MakeDirectory(*(FPaths::ProjectSavedDir()/TEXT("ReachStudy")),true);
            Demo=0;
        }
    }
}

void AHarborMode::SetReference(bool Enable)
{
    if(Enable&&(!IsRayTracingEnabled()||!GRHISupportsRayTracingShaders)){
        UE_LOG(LogTemp,Display,TEXT("SALTMERE path tracing unavailable on this renderer"));
        return;
    }
    auto* Viewport=GetWorld()->GetGameViewport();
    auto& PP=Eye->GetCameraComponent()->PostProcessSettings;
    PP.bOverride_PathTracingSamplesPerPixel=true; PP.PathTracingSamplesPerPixel=Samples;
    PP.bOverride_PathTracingMaxBounces=true; PP.PathTracingMaxBounces=5;
    PP.bOverride_PathTracingEnableDenoiser=true; PP.PathTracingEnableDenoiser=true;
    PP.bOverride_PathTracingMaxPathIntensity=true; PP.PathTracingMaxPathIntensity=12.f;
    PP.bOverride_PathTracingEnableEmissiveMaterials=true;PP.PathTracingEnableEmissiveMaterials=false;
    // The development game cooks the path tracer, but not the editor's
    // debug material permutations. Select only the requested render view.
    const EViewModeIndex Mode=Enable?VMI_PathTracing:VMI_Lit;
    Viewport->ViewModeIndex=Mode;
    ApplyViewMode(Mode,true,*Viewport->GetEngineShowFlags());
    Reference=Viewport->GetEngineShowFlags()->PathTracing;
    UE_LOG(LogTemp,Display,TEXT("SALTMERE reference path tracing %d samples %d"),int(Reference),Samples);
}

void AHarborMode::View(int Index)
{
    // All coordinates are in metres in the same contiguous world.
    const FVector P[]={{-11.6,1.11,1.59},{1.35,12.7,1.68},{-20,28,11},{-2.1,-7.22,1.59},{12.3,1.13,1.62},{.35,-8.51,1.58},
                       {-6.66,1.98,.94},{-3.72,8.61,-.045},{-7.55,7.8,11.6},{30.2,21.76,24.4},{8.214,-.385,1.68}};
    const FVector Aim[]={{22,10,3.45},{34,30.2,6.68},{9,0,5.75},{1.82,-11,1.69},{7.4,-1.69,1.76},{4,6,1.33},
                         {-5.24,3.1,.44},{-1.22,10.2,-1.11},{1,-4,6.6},{64,39,26},{7.854,.209,1.659}};
    Pos=P[Index]*100.;Look=(Aim[Index]-P[Index]).Rotation();Fly=Index==2||Index>=6;
    if(Interactive){Hands=0;Raise=Magnify=0.;WalkPose(0.);}
    Eye->SetActorLocationAndRotation(Pos,Look);
}
bool ACoastScene::IsOccupied(FVector Location) const
{
    for (const auto& Resident : Residents)
        if (FVector::DistSquared2D(Location,Resident.Feet)<2900.)return true;
    return false;
}

void AHarborMode::Move(float D)
{
    auto* PC=GetWorld()->GetFirstPlayerController();
    if(!PC)return;
    auto Press=[PC](FKey Key){return PC->WasInputKeyJustPressed(Key);};
    const bool Walking=PC->IsInputKeyDown(EKeys::W)||PC->IsInputKeyDown(EKeys::A)
        ||PC->IsInputKeyDown(EKeys::S)||PC->IsInputKeyDown(EKeys::D);
    Notice=FMath::Max(0.,Notice-D);
    if(Press(EKeys::Tab))Hints=!Hints;
    if(InspectLeaf>=0.){
        const bool StartWalking=Press(EKeys::W)||Press(EKeys::A)||Press(EKeys::S)||Press(EKeys::D);
        if(Press(EKeys::L)||Press(EKeys::BackSpace)||Press(EKeys::One)||StartWalking||(AtShrub&&Press(EKeys::E))){
            LeaveLeaf();
        }else{
            if(AtShrub){
                TouchAge+=FMath::Min(D,.10f);
                if(TouchAge>=12.65){LeaveLeaf();return;}
                InspectLeaf=FMath::Clamp(TouchAge-1.26,0.,10.);
            }else InspectLeaf=FMath::Min(10.,InspectLeaf+D);
            LeafFrame(InspectLeaf);
            return;
        }
    }else if(Press(EKeys::L)){
        if(Reference)SetReference(false);
        ShowHands(0);Raise=Magnify=0.;WalkPose(0.);
        InspectLeaf=0.;LeafFrame(0.);return;
    }else if(Interactive && !Fly){
        if(Press(EKeys::E)){StartTouch();if(AtShrub)return;}
        if(Press(EKeys::R))ShowHands(Hands==1?0:1);
        if(Press(EKeys::H))ShowHands(Hands==2?0:2);
    }
    if(Walking||Press(EKeys::BackSpace)||Press(EKeys::F)||Press(EKeys::P)||Press(EKeys::One))ShowHands(0);
    if(PC->WasInputKeyJustPressed(EKeys::P))SetReference(!Reference);
    FKey Keys[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::Nine,EKeys::Zero};
    for(int j=0;j<10;j++)if(PC->WasInputKeyJustPressed(Keys[j]))View(j);
    if(PC->WasInputKeyJustPressed(EKeys::V))View(10);
    if(PC->WasInputKeyJustPressed(EKeys::F))Fly=!Fly;
    auto Axis=[PC](FKey A,FKey B){return int32(PC->IsInputKeyDown(A))-int32(PC->IsInputKeyDown(B));};
    float DX=0,DY=0;PC->GetInputMouseDelta(DX,DY);
    if(Hands==0){
    Look.Yaw+=DX*.14+Axis(EKeys::Right,EKeys::Left)*D*80.;
    Look.Pitch=FMath::Clamp(Look.Pitch-DY*.14+Axis(EKeys::Up,EKeys::Down)*D*55.,-86.,86.);
    }
    const FVector Dir=FRotator(Fly?Look.Pitch:0.,Look.Yaw,0).RotateVector(FVector(Axis(EKeys::W,EKeys::S),Axis(EKeys::D,EKeys::A),Fly?Axis(EKeys::E,EKeys::Q):0));
    FVector Target=Pos+Dir.GetSafeNormal()*FMath::Min(D,.08f)*(PC->IsInputKeyDown(EKeys::LeftShift)?850.:310.);
    if(!Fly){
        auto Valid=[this](FVector V){
            const auto X=V.X/100.,Y=V.Y/100.;
            if(Y>2.023 && Y<4.2 && (FMath::Abs(X-4.26)<1.55 || FMath::Abs(X-23.91)<2.05))return false;
            if(Coast&&Coast->IsOccupied(V))return false;
            if(Interactive&&FVector::DistSquared2D(V,PotCentre())<FMath::Square(60.))return false;
            for(FVector2D Tree : {FVector2D(-12.9,-2.41),FVector2D(6.56,-1.23),FVector2D(18.64,-1.14),FVector2D(23.05,-1.56),FVector2D(38.45,-2.6)})
                if(FMath::Square(X-Tree.X)+FMath::Square(Y-Tree.Y)<.52)return false;
            for(double Stall : {-16.,-8.1,9.3,15.4,28.,34.})
                if(Y<-.59&&Y>=-3.1&&FMath::Abs(X-Stall)<2.13)return false;
            for(double Barrel : {-18.,-11.,-4.,7.,13.,28.,34.})
                if(Y>2.42&&Y<4.2&&X>Barrel-.97&&X<Barrel+1.24)return false;
            if(Y<-9.96&&Y>-12.06&&X>-3.1&&X<5.)return false;
            if(FMath::Square(X+3.9)+FMath::Square(Y+6.76)<1.53 ||
               FMath::Square(X-3.8)+FMath::Square(Y+7.45)<1.53 ||
               FMath::Square(X+4.4)+FMath::Square(Y+10.54)<1.53)return false;
            return (X>=-25&&X<=48&&Y>=-3.1&&Y<=4.2)||(X>=-4.9&&X<=5.2&&Y>=-12.5&&Y<=-4.4)
                ||(FMath::Abs(X)<1.12&&Y>=-5.0&&Y<0)||(X>0.85&&X<3.15&&Y>3&&Y<22.5);
        };
        if(!Valid(Pos)){View(0);return;}
        if(!Valid(Target)){
            if(Valid(FVector(Pos.X,Target.Y,Pos.Z)))Target.X=Pos.X;
            else if(Valid(FVector(Target.X,Pos.Y,Pos.Z)))Target.Y=Pos.Y;
            else Target=Pos;
        }
        Target.Z=170.;
    }
    Pos=Target;
    if(Interactive)WalkPose(D);
    else Eye->SetActorLocationAndRotation(Pos,Look);
}
void AHarborMode::DrainFrames(int32 Remaining)
{
    while(FrameWrites.Num()>Remaining){
        if(!FrameWrites[0].Get())FrameError=true;
        FrameWrites.RemoveAt(0,1,EAllowShrinking::No);
    }
}

void AHarborMode::QueueFrame(int32 Width,int32 Height,const TArray<FColor>& Pixels)
{
    // Bound the number of uncompressed frames. The renderer owns the incoming buffer.
    DrainFrames(5);
    FrameWrites.Add(Async(EAsyncExecution::ThreadPool,[Width,Height,Path=FramePath,Data=Pixels](){
        TArray64<uint8> Encoded;
        return FImageUtils::CompressImage(Encoded,TEXT("png"),FImageView(Data.GetData(),Width,Height),-1)
            && FFileHelper::SaveArrayToFile(Encoded,*Path);
    }));
}

void AHarborMode::Film()
{
    struct FTake { FVector Start,End,LookFrom,LookTo; };
    static const FTake Takes[]={
        {{-21,35,13},{-12,31,9},{6,-3,5},{12,-1,5}},
        {{-11,1.3,1.68},{-5.8,1.28,1.74},{16,7,3.8},{17,9,4.7}},
        {{15.7,1.3,1.65},{11.6,1.55,1.6},{8.5,-1.7,1.63},{7.4,-1.2,1.64}},
        {{-1.6,-6.8,1.76},{1,-7.2,1.67},{1.4,-11.65,1.76},{3.1,-11.3,1.62}},
        {{1.1,-8.7,1.73},{0,-4.55,1.67},{2,3,1.1},{4.2,12,2.1}},
        {{2,8,1.7},{2,15,1.9},{31,27,6.6},{30,30,7.3}}
    };
    const int Frames=LeafFilm?240:SeaFilm||WindFilm?120:96, Warmup=LeafFilm?72:36;
    const int Index=Frame/(Frames+Warmup), Local=Frame%(Frames+Warmup)-Warmup;
    if(Frame==0)UGameViewportClient::OnScreenshotCaptured().AddUObject(this,&AHarborMode::QueueFrame);
    if(Index>=(LeafFilm?1:WindFilm?4:SeaFilm?3:static_cast<int>(UE_ARRAY_COUNT(Takes)))){
        UGameViewportClient::OnScreenshotCaptured().RemoveAll(this);
        DrainFrames(0);
        if(FrameError)UE_LOG(LogTemp,Error,TEXT("A film frame could not be saved"));
        FPlatformMisc::RequestExitWithStatus(false,FrameError?1:0);
        return;
    }
    const auto& T=Takes[Index];
    const double Alpha=FMath::Max(0.,Local/double(Frames-1));
    FVector P=FMath::Lerp(T.Start,T.End,Alpha);
    FVector Aim=FMath::Lerp(T.LookFrom,T.LookTo,Alpha);
    if(WindFilm){
        static const FVector Points[]={{14.7,23.1,7.83},{4.32,2.52,3.54},{9.56,.52,1.36},{1.45,7.38,1.49}};
        static const FVector Targets[]={{25.,35.,9.26},{7.25,-.17,4.52},{7.99,.1,1.20},{2.92,8.29,1.35}};
        P=Points[Index];Aim=Targets[Index];
    }else if(SeaFilm){
        if(Index==0){
            P=FVector(4.87,8.+Alpha*5.,-.46+.22*Alpha);
            Aim=FVector(20.,27.,.17+1.65*Alpha);
        }else if(Index==1){
            const double A=WaterTime*.033-2.08;
            const FVector Hull(58.*FMath::Cos(A),86.+27.*FMath::Sin(A),0.);
            P=Hull+FVector(-23.,-21.+4.*Alpha,6.1-3.8*Alpha);
            Aim=Hull+FVector(-3.,0.,4.45);
        }else{
            P=FVector(-2.2+Alpha,17.4+Alpha*3.1,-.61+Alpha*.52);
            Aim=FVector(25.,37.,3.8);
        }
    }
    if(LeafFilm)LeafFrame(FMath::Max(0.,Local/24.));
    else Eye->SetActorLocationAndRotation(P*100.,(Aim-P).Rotation());
    if(Local>=0){
        FramePath=FPaths::ProjectSavedDir()/FString::Printf(TEXT("%s/Frame%04d.png"),LeafFilm?TEXT("LeafFilm"):WindFilm?TEXT("WindFilm"):SeaFilm?TEXT("SeaFilm"):TEXT("Film"),Index*Frames+Local);
        FScreenshotRequest::RequestScreenshot(FramePath,false,false);
    }
    Frame++;
}
void AHarborMode::Tick(float D)
{
    Super::Tick(D);
    if(!Eye)return;
    if((Frame==0||Shot==0||ReferenceFrame==0)&&PipelineStateCache::NumActivePrecacheRequests()>0
        && ++PrecacheWait<480)return;
    if(Compare){
        // Same optical setup as gameplay. Only the comparison run holds world time.
        if(Shot>=(PortraitView?1:DetailViews?4:6)){FPlatformMisc::RequestExit(false);return;}
        if(TourWait==0)View(Shot+(PortraitView?10:DetailViews?6:0));
        const int32 Settle=Reference?Samples+32:96;
        if(++TourWait==Settle)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/FString::Printf(TEXT("%s%d.png"),PortraitView?TEXT("Portrait"):DetailViews?TEXT("Craft"):TEXT("Compare"),Shot+1),false,false);
        if(TourWait==Settle+4){TourWait=0;++Shot;}
        return;
    }
    if(LeafStudy){
        const int32 Settle=Reference?Samples+48:97;
        if(ReferenceFrame==Settle)FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/TEXT("LeafStudy.png"),false,false);
        if(++ReferenceFrame>Settle+5)FPlatformMisc::RequestExit(false);
        return;
    }
    if(ReferenceFrame>=0){
        if(ReferenceFrame==Samples+48 && Reference)
            FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/FString::Printf(TEXT("Path%d.png"),ReferenceView),false,false);
        if(++ReferenceFrame>Samples+52||!Reference)FPlatformMisc::RequestExit(false);
        return;
    }
    if(Coast&&!Reference){
        WaterTime+=FMath::Min(D,.10f);
        Coast->Tide(WaterTime);
    }
    if(Frame>=0){Film();return;}
    if(Shot<0){
        if(Demo>=0)ReachPlayback();
        Move(D);
        if(Demo>=0)RecordReach();
        return;
    }
    if(++TourWait<48)return;
    if(FPlatformTime::Seconds()<Due)return;
    if(Shot>=12){FPlatformMisc::RequestExit(false);return;}
    if(Shot%2==0){
        FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir()/FString::Printf(TEXT("Coast%d.png"),Shot/2+1),false,false);
    }else if(Shot<11)View((Shot+1)/2);
    Shot++;Due=FPlatformTime::Seconds()+2.1;
}
