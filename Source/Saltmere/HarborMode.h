#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "ProceduralMeshComponent.h"
#include "Async/Future.h"
#include "HarborMode.generated.h"

// Each figure keeps a rest pose. Blend weights are baked by tools/residents.py.
struct FPortResident
{
    TWeakObjectPtr<UProceduralMeshComponent> Mesh;
    TArray<FVector> Rest, RestNormals, Positions, Directions;
    TArray<FProcMeshTangent> RestTangents, Tangents;
    TArray<FColor> Weights;
    FVector Feet;
    FVector Forward;
    double Height=0.;
    bool LongCoat=false;
    TWeakObjectPtr<UProceduralMeshComponent> Portrait;
    TWeakObjectPtr<UProceduralMeshComponent> Locks;
    TArray<FVector> Roots, Hair, HairRestNormals, HairNormals;
    TArray<float> Freedom;
    TArray<FProcMeshTangent> Fibre, FibreRest;
};

UCLASS()
class SALTMERE_API ACoastScene : public AActor
{
    GENERATED_BODY()
public:
    ACoastScene();
    virtual void OnConstruction(const FTransform& Transform) override;
    UFUNCTION(CallInEditor, Category="Saltmere") void RebuildCoast();
    void Tide(double Time);
    bool IsOccupied(FVector Location) const;
private:
    UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> Sea;
    UPROPERTY(Transient) TArray<TObjectPtr<class UMaterialInstanceDynamic>> WindMaterials;
    UPROPERTY(Transient) TObjectPtr<class UInstancedStaticMeshComponent> Fleet;
    UPROPERTY(Transient) TObjectPtr<class UInstancedStaticMeshComponent> Boats;
    TArray<FTransform> Moorings;
    TArray<FTransform> Berths;
    struct FBoatLayer
    {
        int32 Index;
        TWeakObjectPtr<UProceduralMeshComponent> Mesh;
    };
    TArray<FBoatLayer> BoatLayers;
    TArray<FVector> Waterlines;
    void BobBoats(double Time);
    TArray<FPortResident> Residents;
    struct FSeabird
    {
        TWeakObjectPtr<UProceduralMeshComponent> Mesh;
        TArray<FVector> Rest,Normals,Positions,Directions;
    };
    TArray<FSeabird> Flock;
    void FlyOverBay(double Time);
    void AnimateResidents(double Time);
    double LastPose=-1.;
};

UCLASS()
class SALTMERE_API AReachHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};

UCLASS()
class SALTMERE_API AHarborMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AHarborMode();
    virtual void BeginPlay() override;
    virtual void Tick(float D) override;
private:
    void View(int Index);
    void Move(float D);
    void Film();
    friend class AReachHUD;
    bool LoadLeaf();
    void LeafFrame(double Seconds);
    void PlaceLeaf(bool AtPlant);
    bool PrepareReach();
    void WalkPose(float D);
    void ShowHands(int32 Mode);
    void StartTouch();
    bool WithinReach() const;
    void ReachPlayback();
    void RecordReach();
    // Distances are centimetres. The target is a real blade on this shrub.
    const FVector PlantPoint=FVector(-875.,218.,135.);
    const FRotator PlantRotation=FRotator(0.,-75.,0.);
    FVector PotCentre() const { return PlantPoint+PlantRotation.RotateVector(FVector(4.,24.,-135.)); }
    TArray<TWeakObjectPtr<UProceduralMeshComponent>> Rig;
    bool Interactive=false, AtShrub=false, Hints=true;
    int32 Hands=0;
    double Raise=0.,Magnify=0.,TouchAge=0.,Notice=0.;
    int32 Demo=-1;
    bool DemoFilm=false;
    int32 DemoChecks=0;
    FVector ReturnPoint=FVector::ZeroVector;
    void LeaveLeaf();
    struct FLeafPart {
        TWeakObjectPtr<UProceduralMeshComponent> Mesh;
        TArray<FVector> P,N,Moving,Rotated;
        TArray<FVector2D> Strain;
        TArray<FProcMeshTangent> T,Turned;
        TArray<FColor> Weights;
    };
    TArray<FLeafPart> LeafParts;
    TWeakObjectPtr<class UPointLightComponent> LeafBounce;
    TWeakObjectPtr<class UDirectionalLightComponent> LeafKey;
    float PreviousKey=0.f, PreviousAngle=0.f;
    bool LeafFilm=false;
    bool LeafStudy=false;
    double InspectLeaf=-1.;
    void QueueFrame(int32 Width,int32 Height,const TArray<FColor>& Pixels);
    void DrainFrames(int32 Remaining);
    TArray<TFuture<bool>> FrameWrites;
    FString FramePath;
    bool FrameError=false;
    void SetReference(bool Enable);
    UPROPERTY() TObjectPtr<ACoastScene> Coast;
    UPROPERTY() TObjectPtr<class ACameraActor> Eye;
    int32 Shot=-1;
    int32 TourWait=0;
    int32 PrecacheWait=0;
    int32 Frame=-1;
    int32 ReferenceFrame=-1;
    int32 ReferenceView=1;
    int32 Samples=48;
    double WaterTime=0;
    bool Reference=false;
    bool SeaFilm=false;
    bool WindFilm=false;
    bool Compare=false;
    bool DetailViews=false;
    bool PortraitView=false;
    double Due=0;
    bool Fly=false;
    FRotator Look;
    FVector Pos;
};
