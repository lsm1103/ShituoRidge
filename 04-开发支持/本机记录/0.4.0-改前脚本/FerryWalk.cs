using UnityEngine;
using UnityEngine.InputSystem;
using System;
using System.Collections.Generic;
using System.Collections;
using System.IO;

public sealed partial class FerryWalk : MonoBehaviour
{
    enum Act { Street, Wages, Turn, Ready, Ring, River, End }
    Act act;
    Vector3 start=new Vector3(-2.037f,2.858f,-.211f);
    Vector3 startOfTurn;
    Quaternion beginRot;
    float clockTime,elapsed,still,travelled,yaw,pitch,manualLook,speed,walkTime;
    float walkCycle;
    Vector3 velocity;
    bool autoWalk,asked,muted,wasWalking,touch,silentRun,started;
    int stageLine,route;
    float birdDue;
    Vector2 thumb,axis;
    readonly Dictionary<string,AudioClip> music=new Dictionary<string,AudioClip>();
    AudioSource bed,voice,melody,forest,cascade,mill;
    float nextEar;
    static float E(float a,float b,float x)=>Mathf.SmoothStep(0,1,Mathf.InverseLerp(a,b,x));
    static float Damp(float x,float dt)=>1-Mathf.Exp(-x*dt);
    public static float Stairs(float z){
        return .89f+.164f*(12-Mathf.Clamp(Mathf.Floor((z-1.5f)/.52f),0,6)-Mathf.Clamp(Mathf.Floor((z-7.25f)/.53f),0,6));
    }
    static float Footing(float z){
        float h=0;
        for(int i=-2;i<=2;i++)h+=Stairs(z+.079f*i);
        return h*.2f;
    }
    static float Bank(float z)=>1.48f+.24f*Mathf.Sin((z-14)*.19f)-.93f*Mathf.Clamp01((11-z)/10);
    static readonly Vector2[] PathDown={
        new Vector2(-1.72f,2.124f),new Vector2(-1.382f,6.364f),new Vector2(-1.424f,10.298f),
        new Vector2(-.686f,14.604f),new Vector2(-.438f,18.69f),new Vector2(.093f,22.896f),
        new Vector2(1.18f,24.313f),new Vector2(3.978f,24.36f)};
    static readonly Vector3[] Barriers={
        new Vector3(-2.93f,15.68f,.649f),new Vector3(-3.125f,18.864f,.674f),
        new Vector3(-2.512f,27.942f,.724f),new Vector3(.285f,31.652f,.651f),new Vector3(-3.417f,22.553f,1.087f),
        new Vector3(2.23f,27.618f,.897f),new Vector3(3.127f,22.004f,.561f),new Vector3(1.17f,19.825f,.67f),
        new Vector3(-3.92f,6.195f,1.146f),new Vector3(-4.006f,13.302f,1.24f),new Vector3(.761f,35.161f,1.34f)};
    static Vector2 Flat(Vector3 p)=>new Vector2(p.x,p.z);
    static Vector3 World(Vector2 p)=>new Vector3(p.x,0,p.y);
    float Distance(Vector3 to)=>Vector2.Distance(Flat(player.root.position),Flat(to));
    bool AtDesk=>!hills&&act==Act.Street && Distance(DeskPos)<2.182f;
    bool AtBoat=>!hills&&act==Act.Street && Distance(Meeting)<1.31f;
    void Awake(){
        var args=Environment.GetCommandLineArgs();
        int at=Array.IndexOf(args,"-ferryCheck");
        silentRun=at>=0&&args.Length>at+1;
        QualitySettings.vSyncCount=0;Application.targetFrameRate=60;
        Application.runInBackground=silentRun;
        touch=Application.isMobilePlatform;
        hills=Array.IndexOf(args,"-terrain")>=0||(!silentRun&&Array.IndexOf(args,"-wharf")<0);
        try{Stage();Sounds();DrawTools();Restart();}
        catch(Exception exc){Debug.LogException(exc);if(silentRun)Application.Quit(3);else enabled=false;return;}
#if UNITY_STANDALONE_OSX || UNITY_EDITOR
        if(silentRun&&hills&&Array.IndexOf(args,"-viewFilm")>=0){StartCoroutine(ViewFilm(args[at+1],args));return;}
        if(silentRun&&hills){StartCoroutine(CheckHills(args[at+1],args));return;}
        if(silentRun&&(Array.IndexOf(args,"-ferryFilm")>=0||Array.IndexOf(args,"-ferryPace")>=0)){
            StartCoroutine(Film(args[at+1],Array.IndexOf(args,"-ferryFilm")>=0));return;
        }
#endif
        if(silentRun)StartCoroutine(Check(args[at+1]));
    }
    AudioSource Channel(float volume,bool loop){
        var a=gameObject.AddComponent<AudioSource>();
        a.playOnAwake=false;a.loop=loop;a.spatialBlend=0;a.volume=volume;return a;
    }
    void Sounds(){
        foreach(var a in Resources.LoadAll<AudioClip>("Sound"))music[a.name]=a;
        music["Chime"]=Resources.Load<AudioClip>("Foundry/Chime");
        bed=Channel(.263f,true);voice=Channel(.829f,false);melody=Channel(.379f,false);
        bed.clip=music["River"];melody.clip=music["Return"];
        forest=Channel(0,true);cascade=Channel(0,true);mill=Channel(0,true);
        forest.clip=music["Breeze"];cascade.clip=music["Cascade"];mill.clip=music["Mill"];
        SoundField(0);
        if(Application.platform!=RuntimePlatform.WebGLPlayer)WakeAudio();
    }
    void WakeAudio(){
        if(started||silentRun)return;
        started=true;bed.Play();forest.Play();cascade.Play();mill.Play();
    }
    void SoundField(float dt){
        Vector3 source=hills?new Vector3(-4.27f,4.4f,91.16f):new Vector3(14.63f,3.108f,20.72f);
        var to=source-player.root.position;
        float distance=to.magnitude;
        float side=Vector3.Dot(eye.transform.right,to.normalized);
        float mix=dt>0?Damp(3.452f,dt):1;
        float rush=hills?1-E(16,77,distance):1-E(8,32,distance);
        float cave=hills?E(74.7f,90.1f,player.root.position.z):0;
        float hush=act==Act.Street?1:.521f;
        void Bring(AudioSource bus,float level,float pan){
            bus.volume=Mathf.Lerp(bus.volume,level,mix);
            if(Application.platform!=RuntimePlatform.WebGLPlayer)
                bus.panStereo=Mathf.Lerp(bus.panStereo,pan,mix);
        }
        Bring(forest,hills?.142f-.058f*cave:.031f,0);
        Bring(bed,hills?.034f:.221f*(.72f+.28f*hush),0);
        Bring(mill,hills?0:.174f*rush*hush,.693f*side);
        Bring(cascade,hills?(.031f+.168f*rush*rush)*(1-.69f*cave):.082f*rush*hush,.664f*side);
        if(!recording||clockTime<nextEar)return;
        nextEar=clockTime+.082f;
        SaveAir(bed);SaveAir(forest);SaveAir(cascade);SaveAir(mill);
    }
    void Play(string clip,float level=1){
        Cue(clip,level*voice.volume);
        if(silentRun||!started)return;
        voice.PlayOneShot(music[clip],level);
    }
    // 空格在行走时只管跳跃，靠近船和账房也不会意外推进剧情。
    float impulse,preparation,recover,ascending,airHeight,airPose,lean;
    bool flying,clearedLip;
    bool BusyFeet=>flying||preparation>0;
    float PressLegs=>preparation>0?E(.097f,.006f,preparation)*.83f:
        Mathf.Sin(Mathf.PI*Mathf.Clamp01(recover/.222f))*.672f;
    void Jump(){
        if(act!=Act.Street||BusyFeet||recover>.122f)return;
        autoWalk=false;
        preparation=.097f;
    }
    void ClearFeet(){
        airPose=airHeight=recover=impulse=preparation=ascending=lean=0;flying=false;
        player.ResetMotion();
    }
    float StepHeight(float dt,Vector2 next,float oldY){
        float floor=hills?Tread(World(next)):Footing(next.y);
        recover=Mathf.Max(0,recover-dt);
        bool onWood=hills?OnTrestle:next.x>1.331f&&next.y>20.8f;
        if(preparation>0){
            preparation=Mathf.Max(0,preparation-dt);
            if(preparation<=0){
                flying=true;clearedLip=false;impulse=5.06f;ascending=0;
                Play("Step"+(onWood?2:0),.209f);
            }
        }
        float y=Mathf.Lerp(oldY,floor,Damp(hills?41:31,dt));
        if(flying){
            const float gravity=16.89f;
            y=oldY+dt*(impulse-.5f*gravity*dt);impulse-=dt*gravity;
            ascending+=dt;
            if(impulse<0&&y<=floor){
                y=floor;recover=.222f;flying=false;
                Play("Step"+(onWood?3:1),Mathf.Min(.71f,.46f-impulse*.029f));
                impulse=0;
            }
        }
        airHeight=flying?Mathf.Max(0,y-floor):0;
        airPose=E(.007f,.322f,airHeight);
        return y;
    }
    void Restart(){
        act=Act.Street;elapsed=0;clockTime=0;walkTime=0;ClearFeet();closeUp=false;
        sampleSeconds=0;sampleFrames=0;ResetPointer();
        asked=autoWalk=wasWalking=false;birdDue=4.63f;
        player.root.SetPositionAndRotation(start,Quaternion.Euler(0,7.5f,0));
        yaw=HomeYaw;pitch=HomeTilt;desiredRange=DefaultRange;manualLook=0;
        velocity=Vector3.zero;speed=still=travelled=0;
        route=0;walkCycle=player.stepTime;
        voice.Stop();melody.Stop();nextEar=0;
        if(hills){
            branch=downhill=faceFalls=false;
            var entry=new Vector3(-1.97f,0,0);
            entry.y=Tread(entry);player.root.SetPositionAndRotation(entry,Quaternion.Euler(0,17,0));
            AnimateWorld(0);Follow(0,true);Lighting(0);
            SoundField(0);Debug.Log("[山口] 初见狮驼岭");return;
        }
        ferry.SetPositionAndRotation(Moored,Quaternion.identity);
        heng.root.localRotation=Quaternion.Euler(0,-161,0);
        clerk.root.rotation=Quaternion.Euler(0,114,0);
        AnimateWorld(0);Follow(0,true);Lighting(0);
        SoundField(0);Debug.Log("[渡口] 沿街出发");
    }
    void Enter(Act next){
        act=next;elapsed=0;autoWalk=false;stageLine=0;velocity=Vector3.zero;
        if(next==Act.Wages){asked=true;beginRot=player.root.rotation;}
        if(next==Act.Turn){startOfTurn=player.root.position;beginRot=player.root.rotation;}
        if(next==Act.Ring){chimed=false;}
        if(next==Act.River){
            Play("Oar",.68f);
            Cue("Return",melody.volume);
            if(started&&!silentRun)melody.Play();
        }
        Debug.Log("[渡口] "+new[]{"回到街上","询问工钱","阿衡回头","等候玩家摇铃","提铃","渡船离岸","船过回首桥"}[(int)next]+$" 走过 {travelled:F1} 米");
    }
    void ActionKey(){
        switch(act){
            case Act.Street:
                if(BusyFeet)return;
                if(hills){
                    autoWalk=!autoWalk;
                    if(autoWalk){ChooseSlope();manualLook=aligning=0;}
                    return;
                }
                if(AtBoat){Enter(Act.Turn);return;}
                if(AtDesk){Enter(Act.Wages);return;}
                autoWalk=!autoWalk;
                if(autoWalk){ChooseRoute();manualLook=aligning=0;}
                break;
            case Act.Wages:
                if(elapsed>.197f){if(++stageLine>3)Enter(Act.Street);else elapsed=0;}
                break;
            case Act.Turn:
                if(elapsed>.65f)elapsed=elapsed<2.38f?2.4f:elapsed<4.66f?4.69f:elapsed<6.81f?6.84f:9.28f;
                break;
            case Act.Ready:Enter(Act.Ring);break;
            case Act.End:Restart();break;
        }
    }
    void ChooseRoute(){
        var here=Flat(player.root.position);route=0;
        if(here.y>25.1f){route=here.x>=1.41f?7:6;return;}
        while(route<6&&here.y>PathDown[route].y-.151f)route++;
        if(route==6&&here.x>.962f&&here.y>23.184f)route=7;
    }
    void Update(){
        if(silentRun||crossing||!Application.isFocused)return;
        FitOutput();Measure();
        var dt=Mathf.Min(Time.unscaledDeltaTime,.069f);
        Read(dt);
        if(!crossing)Tick(dt,axis,boost);
    }
    bool chimed;
    void Tick(float dt,Vector2 controls,bool run){
        clockTime+=dt;elapsed+=dt;
        if(act==Act.Street){
            // 将输入按时间细分，防止低帧率下碰墙、阶沿和急转向产生截然不同的结果。
            int count=Mathf.Clamp(Mathf.CeilToInt(dt*82),1,7);
            for(int step=0;step<count&&act==Act.Street;step++)Walk(dt/count,controls,run);
            if(clockTime>=birdDue){Play("Bird",.082f);birdDue=clockTime+17.5f;}
        }else{
            speed=Mathf.MoveTowards(speed,0,dt*6);
            if(act==Act.Wages){
                var look=Quaternion.LookRotation(World(Flat(DeskPos-player.root.position)));
                player.root.rotation=Quaternion.Slerp(player.root.rotation,look,Damp(8,dt));
                clerk.root.rotation=Quaternion.Slerp(clerk.root.rotation,Quaternion.LookRotation(World(Flat(player.root.position-DeskPos))),Damp(7,dt));
                if(elapsed>new[]{3.124f,3.385f,2.165f,4.491f}[stageLine])ActionKey();
            }else if(act==Act.Turn){
                float s=E(0,1.13f,elapsed);
                player.root.position=Vector3.Lerp(startOfTurn,Meeting,s);
                player.root.rotation=Quaternion.Slerp(beginRot,Quaternion.Euler(0,88,0),E(.04f,.971f,elapsed));
                speed=Vector3.Distance(startOfTurn,Meeting)*Mathf.Sin(s*Mathf.PI);
                player.SetDistance(dt*speed,dt,speed,0);
                if(elapsed>9.26f)Enter(Act.Ready);
            }else if(act==Act.Ring){
                if(!chimed&&elapsed>=.868f){
                    chimed=true;Play("Chime",1.087f);
                    Debug.Log("[渡口] 第九声，铃舌触壁");
                }
                if(elapsed>=2.172f)Enter(Act.River);
            }else if(act==Act.River){
                player.root.rotation=Quaternion.Slerp(player.root.rotation,Quaternion.LookRotation(World(Flat(heng.root.position-player.root.position))),Damp(3,dt));
                if((elapsed>3.5f&&elapsed-dt<=3.5f)||(elapsed>7.039f&&elapsed-dt<=7.039f))Play("Oar",.447f);
                if(elapsed>=14.375f)Enter(Act.End);
            }
        }
        AnimateWorld(dt);Follow(dt,false);
        Lighting(act==Act.River?E(0,2.148f,elapsed):0);
        SoundField(dt);

    }
    Vector2 Limit(Vector2 to){
        to.y=Mathf.Clamp(to.y,-1.327f,31.96f);
        for(int n=0;n<Barriers.Length;n++){
            var c=Barriers[n];
            if(c.y==22.004f&&airHeight>.139f)continue;
            var r=new Vector2(c.x,c.y);var v=to-r;
            if(v.sqrMagnitude<c.z*c.z)to=r+(v.sqrMagnitude<.0001f?Vector2.left:v.normalized)*c.z;
        }
        float left=-2.825f+.295f*Mathf.Cos(to.y*.47f);
        float right=Bank(to.y)-.582f;
        if(to.y>21.276f&&to.y<27.879f)right=4.133f;
        to.x=Mathf.Clamp(to.x,left,right);
        return to;
    }
    void Walk(float dt,Vector2 controls,bool run){
        var pos=player.root.position;Vector2 here=Flat(pos);
        var wish=Quaternion.Euler(0,actualYaw,0)*World(controls);
        if(controls.sqrMagnitude>.012f)autoWalk=false;
        if(hills&&autoWalk)wish=Climb(here);
        else if(hills&&manualLook==0&&controls.y>.183f&&Mathf.Abs(controls.x)<.026f&&!flying)
            wish=ForwardOnSlope(dt,here,wish,controls.y,run);
        else if(autoWalk){
            if(Vector2.Distance(here,PathDown[route])<.279f){
                if(route==7){autoWalk=false;Enter(Act.Turn);return;}
                route++;
            }
            var want=PathDown[route];
            wish=World((want-here).normalized);
        }
        float max=autoWalk?(hills?(run?3.81f:1.93f):1.568f):run?3.808f:1.504f;
        bool moving=wish.sqrMagnitude>.0001f;
        float alignment=moving?Vector3.Dot(wish.normalized,player.root.forward):1;
        // 急掉头先换支撑脚，转髋后再迈开。避免脚尖还朝前，整个人就向后滑。
        float pace=flying?1:Mathf.Lerp(.22f,1,E(-.97f,.47f,alignment));
        var wantSpeed=wish*(max*pace);
        float rate=!moving?18.4f:Vector3.Dot(wish,velocity)<0?26:run?13.85f:10.71f;
        // 起跳初段离开绳盘的一刻，仍按起跑方向蹬地。横向速度独立于前一帧的碰撞。
        if(flying&&moving&&airHeight>.139f&&!clearedLip){
            clearedLip=true;
            velocity=Vector3.MoveTowards(velocity,wantSpeed,Mathf.Min(max*.741f,2.57f));
        }
        velocity=Vector3.MoveTowards(velocity,wantSpeed,dt*(flying?4.25f:rate));
        Vector2 raw=here+Flat(velocity)*dt;
        if(!hills&&here.x>Bank(here.y)-.56f){
            raw.y=Mathf.Clamp(raw.y,21.29f,27.866f);
        }
        var next=hills?LimitPath(raw):Limit(raw);
        var delta=World(next-here);
        // 保留障碍物的切向分量。解除按键或反向输入时不再抵消旧的穿墙速度。
        if(dt>.000001f&&(next-raw).sqrMagnitude>1e-12f)velocity=Vector3.ClampMagnitude(delta/dt,velocity.magnitude);
        float distance=delta.magnitude;
        float actual=dt>.00001f?distance/dt:0;
        speed=Mathf.Lerp(speed,actual,Damp(24,dt));
        travelled+=distance;
        float turning=0;
        if(distance>.0001f){
            var desired=Quaternion.LookRotation(moving&&alignment<-.15f?wish:delta);
            turning=Mathf.Clamp(Mathf.DeltaAngle(player.root.eulerAngles.y,desired.eulerAngles.y)/72,-1,1);
            player.root.rotation=Quaternion.RotateTowards(player.root.rotation,desired,dt*(flying?269:Mathf.Lerp(542,788,E(36,142,Quaternion.Angle(player.root.rotation,desired)))));
            walkTime+=dt;still=0;wasWalking=true;
        }else still+=dt;
        // 仅在自动到达听瀑台后面向水帘。任何移动都可立即接手，不带动镜头。
        if(hills&&faceFalls){
            if(moving||flying)faceFalls=false;
            else if(speed<.46f){
                var target=Quaternion.LookRotation(World(new Vector2(-3.61f,96.36f)-next));
                player.root.rotation=Quaternion.RotateTowards(player.root.rotation,target,dt*126f);
                if(Quaternion.Angle(player.root.rotation,target)<.2f)faceFalls=false;
            }
        }
        lean=Mathf.Lerp(lean,turning,Damp(7.93f,dt));
        player.root.position=new Vector3(next.x,StepHeight(dt,next,pos.y),next.y);
        player.SetDistance(distance,dt,speed,airPose);
        if(hills&&autoWalk&&manualLook==0)GuideRidge(dt,next,branch,downhill,mark);
        if(!hills&&autoWalk&&manualLook==0){
            float look=next.y<19?Mathf.Lerp(HomeYaw,10.16f,E(1.8f,12,next.y)):Mathf.Lerp(10.16f,76,E(18.517f,24.083f,next.y));
            if(next.x>1.221f)look=83;
            yaw=Mathf.MoveTowardsAngle(yaw,Mathf.LerpAngle(yaw,look,Damp(2.147f,dt)),dt*88.5f);
            pitch=Mathf.MoveTowards(pitch,Mathf.Lerp(pitch,Mathf.Lerp(2.76f,5.31f,E(4,19,next.y)),Damp(2.436f,dt)),dt*42f);
        }
        int foot=Mathf.FloorToInt(player.stepTime*2+.061f);
        if(foot!=Mathf.FloorToInt(walkCycle*2+.061f)&&speed>.46f&&!BusyFeet&&recover<.12f){
            bool wood=hills?OnTrestle:pos.x>1.331f&&pos.z>20.8f;
            Play("Step"+((wood?2:0)+(foot&1)),wood?.38f:.302f);
        }
        walkCycle=player.stepTime;
    }
    float sampleSeconds;
    int sampleFrames;
    bool measuredStreet,measuredBoat,measuredRidge;
    void Measure(){
        if(clockTime<2.7f||Time.unscaledDeltaTime>.219f)return;
        bool street=act==Act.Street;
        if(hills?measuredRidge:street?measuredStreet:measuredBoat)return;
        if(!street&&act!=Act.River){sampleSeconds=0;sampleFrames=0;return;}
        sampleSeconds+=Time.unscaledDeltaTime;sampleFrames++;
        if(sampleSeconds<4)return;
        string samplePlace=hills?"[山口] 山道":street?"[渡口] 沿街":"[渡口] 离岸";
        Debug.Log($"{samplePlace}取样 {sampleSeconds:F2} 秒，{sampleFrames} 帧，均值 {sampleFrames/sampleSeconds:F1} 帧每秒，分辨率 {Screen.width}×{Screen.height}");
        if(hills)measuredRidge=true;else if(street)measuredStreet=true;else measuredBoat=true;
        sampleSeconds=0;sampleFrames=0;
    }
    void AnimateWorld(float dt){
        float life=clockTime,walk=act==Act.End?14.375f:act==Act.River?elapsed:0;
        
        if(hills){
            player.Animate(life,dt,speed,0,1,0,0,0,0);
            player.Feet(dt,speed,airPose,PressLegs,Mathf.Clamp01(-impulse*.218f),lean,true);
            FollowBell(0,0);return;
        }
        var boat=Moored+new Vector3(3.31f*E(0,6.27f,walk),.039f*Mathf.Sin(life*1.827f)+.019f*Mathf.Sin(life*.622f),2.539f*walk*(.437f+.563f*E(0,5.65f,walk)));
        float turn=17.83f*E(0,2.7f,walk)*(1-E(2.7f,6.12f,walk));
        ferry.SetPositionAndRotation(boat,Quaternion.Euler(.431f*Mathf.Sin(life*1.087f),turn,.917f*Mathf.Sin(life*1.553f)));
        float greet=act==Act.Turn?E(.41f,1.681f,elapsed):act>=Act.Ready?1:0;
        float face=act==Act.Street?E(7,1.52f,Distance(Meeting))*.422f:0;
        float show=act==Act.Turn?E(1.303f,2.382f,elapsed)*(1-E(5.213f,6.607f,elapsed)):0;
        float lift=act==Act.Ring?E(.048f,.714f,elapsed)*(1-E(1.39f,2.17f,elapsed)):0;
        float shake=act==Act.Ring?Mathf.Sin((elapsed-.815f)*20.246f)*E(.423f,.825f,elapsed)*(1-E(.9f,1.785f,elapsed)):0;
        float bye=E(1.75f,3.074f,walk)*(1-E(6.388f,9.818f,walk));
        float headLook=act==Act.Street?E(9,2.35f,Distance(Meeting))*Mathf.Clamp(Mathf.DeltaAngle(player.root.eulerAngles.y,88),-42,42):0;
        player.Animate(life,dt,speed,headLook,1+show*10+lift*14, lift,0,0,shake);
        player.Feet(dt,speed,airPose,PressLegs,Mathf.Clamp01(-impulse*.218f),lean,act==Act.Street);
        heng.root.localRotation=Quaternion.Euler(0,Mathf.Lerp(-165,-103,Mathf.Max(greet,face))-show*13-69*E(.36f,4.381f,walk),0);
        heng.Animate(life,dt,0,Mathf.Max(greet,face)*9.41f+show*13.461f,Mathf.Sin(life*2.93f)*1.48f+show*(18.67f*(1-E(3.069f,4.16f,elapsed))-2.26f),0,show,bye);
        clerk.Animate(life,dt,0,act==Act.Wages?5:0,act==Act.Wages?-2:18);
        clerk.WithBook(ledger,life,act==Act.Wages);
        for(int i=0;i<crowd.Count-2;i++)crowd[i].Animate(life,dt);
        for(int i=0;i<2;i++){
            var onBridge=crowd[crowd.Count-2+i];
            float phase=life*.131f+(i==0?-.59f:2.524f);
            float x=9.636f+7.924f*Mathf.Sin(phase);
            float h=6.38f-5.11f*Mathf.Pow(Mathf.Abs(x-9.636f)/14.2f,1.55f);
            float direction=Mathf.Clamp(Mathf.Cos(phase)*6.4f,-1,1);
            onBridge.root.SetPositionAndRotation(new Vector3(x,h,42.04f+i*.963f),Quaternion.Euler(0,180-90*direction,0));
            onBridge.Animate(life,dt,Mathf.Abs(1.038f*Mathf.Cos(phase)));
        }
        foreach(var g in onDeck)g.Animate(life,dt);
        onDeck[onDeck.Count-1].Row(pole,life,walk);
        FollowBell(lift,shake);
    }
    void FollowBell(float lift,float shake){
        Vector3 hip=player.bone[0].position+player.root.TransformVector(new Vector3(.223f,.001f,.035f));
        var hand=player.bone[19].position+player.root.TransformVector(new Vector3(.018f,.026f,.083f));
        bell.position=Vector3.Lerp(hip,hand,E(.018f,.84f,lift));
        bell.rotation=player.root.rotation*Quaternion.Euler(12*Mathf.Sin(player.stepTime*6.283f)*Mathf.Clamp01(speed)+52*shake,24,7+14*shake);
        if(tongue)tongue.localRotation=tongueRest*Quaternion.Euler(0,0,shake*25);
    }
}
