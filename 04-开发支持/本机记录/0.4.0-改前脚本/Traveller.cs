using UnityEngine;
using UnityEngine.Rendering;

// 四段基础动作加上转头、落脚和双臂的两节骨骼求解。所有坐标以米为单位。
public sealed class Traveller
{
    public readonly Transform root;
    public readonly Transform[] bone;
    public readonly int role;
    public readonly SkinnedMeshRenderer body;
    readonly WharfAssets.Motion idle,walk,run,wave;
    readonly float offset;
    readonly Quaternion armBind,leftRest,rightRest;
    float stride;
    public bool sitting;
    public int posture;
    public float stepTime=>stride;
    public Vector3 Point(float x,float y,float z)=>root.TransformPoint(new Vector3(x,y,z));
    public Traveller(WharfAssets library,int variant,Transform parent,Vector3 pos,float yaw,float scale=1,float h=1){
        role=variant;
        var data=library.people[variant];
        root=new GameObject(data.mesh.name).transform;
        root.SetParent(parent,false);
        bone=new Transform[library.names.Length];var bind=new Matrix4x4[bone.Length];
        for(int j=0;j<bone.Length;j++){
            var link=new GameObject(library.names[j]).transform;
            link.SetParent(library.parent[j]<0?root:bone[library.parent[j]],false);
            link.SetLocalPositionAndRotation(library.local[j],library.rest[j]);
            bone[j]=link;
            bind[j]=link.worldToLocalMatrix*root.localToWorldMatrix;
        }
        for(int i=0;i<2;i++){
            int foot=i==0?13:22;
            bootRest[i]=Quaternion.Inverse(root.rotation)*bone[foot].rotation;
            toeRest[i]=bone[foot+1].localRotation;
        }
        armBind=bone[17].rotation;leftRest=bone[10].rotation;rightRest=bone[19].rotation;
        if(data.mesh.bindposeCount==0)data.mesh.bindposes=bind;
        body=root.gameObject.AddComponent<SkinnedMeshRenderer>();
        body.sharedMesh=data.mesh;body.bones=bone;body.rootBone=bone[0];body.sharedMaterials=data.materials;
        body.updateWhenOffscreen=role<2;
        body.localBounds=new Bounds(Vector3.zero,new Vector3(2.65f,3.8f,2.5f));
        body.lightProbeUsage=LightProbeUsage.Off;body.reflectionProbeUsage=ReflectionProbeUsage.Off;
        root.SetLocalPositionAndRotation(pos,Quaternion.Euler(0,yaw,0));root.localScale=new Vector3(scale,scale*h,scale);
        idle=library.motions["Idle"];walk=library.motions["Walk"];run=library.motions["Run"];wave=library.motions["Wave"];
        offset=role<2?0:Mathf.Repeat(Mathf.Abs(pos.x*7.17f+pos.z*23.63f),5);
    }
    static void Sample(WharfAssets.Motion m,float time,out int a,out int b,out float t){
        float n=Mathf.Repeat(time/m.length,1f)*(m.count-1);
        a=Mathf.Min(m.count-2,(int)n);b=a+1;t=n-a;
    }
    public void Animate(float time,float dt,float speed=0,float look=0,float tilt=0,float lift=0,float show=0,float goodbye=0,float shake=0){
        if(role==0){
            float twitch=Mathf.Max(0,Mathf.Sin(time*2.453f))*.08f+Mathf.Pow(Mathf.Max(0,Mathf.Cos(time*1.924f+.451f)),12)*.57f;
            body.SetBlendShapeWeight(0,Mathf.Clamp01(twitch+.49f*lift)*100);
        }
        if(role==1){
            float blink=Mathf.Clamp01(1-Mathf.Abs(Mathf.Repeat(time+1.047f,3.617f)-1.279f)/.115f);
            body.SetBlendShapeWeight(0,blink*100);
            body.SetBlendShapeWeight(1,9+show*91+goodbye*23);
            float syllable=Mathf.Clamp01(show+goodbye)*Mathf.Clamp01(.41f+.44f*Mathf.Sin(time*19.63f)+.19f*Mathf.Sin(time*13.19f));
            body.SetBlendShapeWeight(2,78*syllable);
            body.SetBlendShapeWeight(3,Mathf.Clamp01(show*.66f+goodbye*.404f+.212f*Mathf.Sin(time*4.408f))*100);
        }
        float w=Mathf.SmoothStep(0,1,Mathf.Clamp01(speed*1.54f));
        float fast=role==0?sprintMix:Mathf.InverseLerp(1.93f,3.2f,speed);
        if(role!=0&&speed>.04f)stride+=dt*speed/Mathf.Lerp(1.39f,2.28f,fast);
        Sample(idle,time+offset,out int i,out int j,out float t);
        Sample(walk,stride*walk.length,out int a,out int b,out float r);
        Sample(run,stride*run.length,out int ra,out int rb,out float rt);
        Sample(wave,time+offset,out int f,out int g,out float s);
        Vector3 p=Vector3.Lerp(idle.hips[i],idle.hips[j],t);
        if(w>0)p=Vector3.Lerp(p,Vector3.Lerp(Vector3.Lerp(walk.hips[a],walk.hips[b],r),Vector3.Lerp(run.hips[ra],run.hips[rb],rt),fast),w);
        if(role==0){p.x*=.799f;p.y=Mathf.Lerp(.896f,p.y,.813f);}
        bone[0].localPosition=p;
        for(int k=0;k<bone.Length;k++){
            var q=Quaternion.Slerp(idle.joint[i,k],idle.joint[j,k],t);
            if(w>0){
                Quaternion cycle=Quaternion.Slerp(walk.joint[a,k],walk.joint[b,k],r);
                if(fast>0)cycle=Quaternion.Slerp(cycle,Quaternion.Slerp(run.joint[ra,k],run.joint[rb,k],rt),fast);
                q=Quaternion.Slerp(q,cycle,w);
            }
            if(goodbye>0&&k>=16&&k<=19)q=Quaternion.Slerp(q,Quaternion.Slerp(wave.joint[f,k],wave.joint[g,k],s),goodbye);
            bone[k].localRotation=q;
        }
        float glance=role>=2?10*Mathf.Sin(time*.579f+offset*6):2.37f*Mathf.Sin(time*1.346f+offset);
        Turn(3,Vector3.up,look*.22f);
        Turn(5,Vector3.up,look*.78f+glance);
        Turn(5,Vector3.right,tilt);
        if(sitting){
            float rhythm=Mathf.Sin(1.477f*time+offset*4.15f);
            Turn(3,Vector3.right,4+4.716f*(posture%4)+2.373f*rhythm);
            Turn(3,Vector3.forward,posture%3==0?-6:3);
            Turn(5,Vector3.up,posture%2==1?23.4f:-18.2f);
            Turn(5,Vector3.right,posture%3==0?4:posture%3==1?16.3f:-12.48f);
            Chain(11,12,13,new Vector3(-.145f,.572f,.479f),new Vector3(-.166f,1.012f,.445f),1);
            Chain(20,21,22,new Vector3(.14f,.554f,.524f),new Vector3(.2f,.98f,.442f),1);
            Chain(8,9,10,new Vector3(-.18f,1.023f,.38f),new Vector3(-.24f,1.08f,.13f),1);
            Chain(17,18,19,new Vector3(.156f,1.05f,.397f),new Vector3(.216f,1.056f,.18f),1);
            if(posture%3==1)Chain(17,18,19,new Vector3(.123f,1.423f,.218f),new Vector3(.387f,1.19f,.226f),1);
            if(posture%3==0)Chain(8,9,10,new Vector3(.09f,1.149f,.217f),new Vector3(-.294f,1.102f,.218f),1);
        }
        if(lift>0){
            Chain(17,18,19,new Vector3(.166f,1.307f+shake*.07f,.312f+shake*.064f),new Vector3(.448f,1.021f,.126f),lift);
            Chain(8,9,10,new Vector3(.045f,1.258f,.303f),new Vector3(-.342f,1.039f,.154f),lift*.925f);
        }
        if(show>0){
            Chain(17,18,19,new Vector3(.102f,.986f,.292f),new Vector3(.345f,1.1f,.254f),show);
            var patch=Vector3.Lerp(bone[17].position,bone[18].position,.46f);
            Vector3 normal=bone[17].rotation*Quaternion.Inverse(armBind)*new Vector3(.724f,.617f,.31f).normalized;
            var tip=patch+normal*.119f;
            Vector3 target=tip+root.TransformVector(new Vector3(-.114f,-.04f,.069f));
            // 有弧度地从袖外探到蓝补丁，再绕开手肘收掌。两端姿势和原本的贴片定位均保留。
            Chain(8,9,10,root.InverseTransformPoint(target),new Vector3(-.268f,1.117f,.342f),show,.214f);
            AimHand(-1,tip-bone[10].position,-normal,show);
            AimHand(1,root.TransformDirection(new Vector3(-.11f,-.86f,.41f)),root.TransformDirection(Vector3.left),show*.894f);
            Turn(5,Vector3.forward,-5*show);
        }
    }
    void AimHand(int side,Vector3 direction,Vector3 inward,float t){
        Vector3 axis=new Vector3(side*.2835f,-.6073f,.7422f);
        Vector3 palm=new Vector3(-side*.721f,-.645f,-.2524f);
        Quaternion q=Quaternion.LookRotation(direction,inward)*Quaternion.Inverse(Quaternion.LookRotation(axis,palm));
        var hand=bone[side<0?10:19];
        hand.rotation=Quaternion.Slerp(hand.rotation,q*(side<0?leftRest:rightRest),t);
    }
    void Turn(int i,Vector3 axis,float angle){
        bone[i].rotation=Quaternion.AngleAxis(angle,root.TransformDirection(axis))*bone[i].rotation;
    }
    void Chain(int a,int b,int c,Vector3 target,Vector3 hint,float t,float arc=0){
        Transform s=bone[a],m=bone[b],e=bone[c];
        Vector3 goal=Vector3.Lerp(e.position,root.TransformPoint(target),t);
        if(arc>0)goal+=root.TransformVector(Vector3.forward)*(arc*Mathf.Sin(Mathf.PI*t));
        float len1=Vector3.Distance(s.position,m.position),len2=Vector3.Distance(m.position,e.position);
        Vector3 dir=(goal-s.position).normalized;
        float dist=Mathf.Clamp((goal-s.position).magnitude,Mathf.Abs(len1-len2)+.001f,len1+len2-.001f);
        goal=s.position+dir*dist;
        float x=(len1*len1+dist*dist-len2*len2)/(2*dist);
        float y=Mathf.Sqrt(Mathf.Max(0,len1*len1-x*x));
        Vector3 bend=Vector3.ProjectOnPlane(Vector3.Lerp(m.position,root.TransformPoint(hint),t)-s.position,dir).normalized;
        Vector3 elbow=s.position+dir*x+bend*y;
        s.rotation=Quaternion.FromToRotation(m.position-s.position,elbow-s.position)*s.rotation;
        m.rotation=Quaternion.FromToRotation(e.position-m.position,goal-m.position)*m.rotation;
    }
    public void WithBook(Transform book,float time,bool asked){
        float y=1.167f+.013f*Mathf.Sin(time*1.417f)+(asked?.081f:0);
        book.SetPositionAndRotation(Point(.014f,y,.309f),root.rotation*Quaternion.Euler(-24,5,3));
        Chain(8,9,10,new Vector3(-.163f,y-.068f,.234f),new Vector3(-.331f,1.044f,.072f),1);
        Chain(17,18,19,new Vector3(.171f,y-.057f,.226f),new Vector3(.332f,1.026f,.048f),1);
    }
    public void Row(Transform pole,float t,float journey){
        float cycle=journey*Mathf.PI*.609f;
        float moving=Mathf.Clamp01(journey*.816f);
        float scull=Mathf.Sin(cycle)*moving;
        float lower=.162f*Mathf.Cos(cycle)*moving;
        Vector3 pivot=new Vector3(-.003f+scull*.12f,1.293f+lower,.442f+.013f*Mathf.Sin(t*2.016f));
        Quaternion tilt=Quaternion.Euler(-14.3f,0,scull*17.92f-3);
        pole.SetPositionAndRotation(root.TransformPoint(pivot),root.rotation*tilt);
        Vector3 left=pivot+tilt*new Vector3(-.026f,.093f,-.088f);
        Vector3 right=pivot+tilt*new Vector3(.037f,-.182f,-.081f);
        Chain(8,9,10,left,new Vector3(-.319f,1.162f,.218f),1);
        Chain(17,18,19,right,new Vector3(.343f,1.078f,.182f),1);
        Turn(5,Vector3.right,13-5*scull);
    }
    // 保留背篓、肩腰的原动捕节奏，双腿依据实走距离排步，接触点锁在石阶上。
    readonly Quaternion[] bootRest=new Quaternion[2],toeRest=new Quaternion[2];
    readonly Vector3[] stancePoint=new Vector3[2];
    readonly Quaternion[] stanceFacing=new Quaternion[2];
    readonly int[] planted={-1,-1};
    readonly Vector3[] ankle=new Vector3[2];
    readonly Quaternion[] shoe=new Quaternion[2];
    float pelvisCorrection,walkMix,sprintMix,lastMovement;
    float packSwing,packDrop;
    public void SetDistance(float metres,float dt,float speed,float lift){
        float fast=Mathf.SmoothStep(0,1,Mathf.InverseLerp(1.88f,3.36f,speed));
        sprintMix=Mathf.MoveTowards(sprintMix,fast,dt*4.84f);
        float cycle=Mathf.Lerp(1.342f,2.494f,sprintMix);
        stride+=metres/cycle*(1-.887f*lift);
        lastMovement=metres;
    }
    public void ResetMotion(){
        stride=walkMix=sprintMix=pelvisCorrection=lastMovement=packSwing=packDrop=0;
        planted[0]=planted[1]=-1;
    }
    static float Ease(float a,float b,float v)=>Mathf.SmoothStep(0,1,Mathf.InverseLerp(a,b,v));
    public System.Func<Vector3,float> SampleGround;
    float SoleGround(Vector3 q)=>SampleGround!=null?SampleGround(q):FerryWalk.Stairs(q.z);
    public void Feet(float dt,float speed,float flight,float crouch,float fall,float lean,bool free){
        float k=1-Mathf.Exp(-dt*13.61f);
        walkMix=Mathf.Lerp(walkMix,Mathf.Clamp01(speed*1.68f),k);
        float movement=walkMix;
        float cycle=Mathf.Lerp(1.342f,2.494f,sprintMix);
        float support=Mathf.Lerp(.559f,.322f,sprintMix);
        float step=cycle*support;
        float scale=root.lossyScale.y;
        float pelvis=0;
        float strideBias=Mathf.Lerp(.5f,.419f,sprintMix);
        var hips=bone[0];
        // 带些前倾，双肩随着负重反向转动。跳起时收膝，一脚引领，一脚跟上。
        Turn(2,Vector3.right,3.2f+movement*2.39f+8*crouch+flight*5.9f);
        Turn(3,Vector3.forward,-lean*4.7f);
        Turn(5,Vector3.right,-1.95f-4.7f*crouch);
        float runJump=flight*Mathf.Clamp01(speed*.66f);
        for(int i=0;i<2;i++){
            int side=i==0?-1:1,thigh=i==0?11:20;
            float phase=Mathf.Repeat(stride+.5f*i,1);
            int stepIndex=Mathf.FloorToInt(stride+.5f*i);
            bool contact=phase<support;
            float t=Mathf.Clamp01((phase-support)/(1-support));
            float through=Ease(0,1,t);
            float z=contact?step*strideBias-phase*cycle:Mathf.Lerp(step*(strideBias-1),step*strideBias,through);
            float l=Mathf.Lerp(.078f,.068f,sprintMix)+.007f*Mathf.Cos(phase*6.2832f);
            float lateral=side*Mathf.Lerp(.116f,l,movement);
            Vector3 basePos=root.position+root.rotation*new Vector3(lateral,0,z*movement);
            Quaternion tangent=root.rotation;
            if(contact&&movement>.38f&&flight<.05f&&free&&lastMovement>.00001f){
                Vector3 err=stancePoint[i]-basePos;err.y=0;
                if(planted[i]!=stepIndex||err.sqrMagnitude>.0156f||Quaternion.Angle(stanceFacing[i],tangent)>21){
                    stancePoint[i]=basePos;stanceFacing[i]=tangent;planted[i]=stepIndex;
                }
                float anchor=Ease(.38f,.92f,movement)*(1-Ease(support-.079f,support,phase));
                basePos=Vector3.Lerp(basePos,stancePoint[i],anchor);
                tangent=Quaternion.Slerp(tangent,stanceFacing[i],anchor*.943f);
            }else planted[i]=-1;
            float toeOff=Mathf.Lerp(30,43,sprintMix);
            float degree=(contact?Mathf.Lerp(-8.65f,-3.4f,sprintMix)*(1-Ease(0,.134f,phase))+toeOff*Ease(support*.708f,support,phase)
                         :Mathf.Lerp(toeOff,Mathf.Lerp(-8.65f,-3.4f,sprintMix),Ease(.09f,.736f,t))+14*sprintMix*Mathf.Sin(t*Mathf.PI*2))*movement;
            if(!contact)degree+=Mathf.Sin(t*Mathf.PI)*4.6f;
            float angle=degree*Mathf.Deg2Rad;
            float pivot=(degree>0?.185f:-.06f)*scale;
            float shoeLift=.0844f*scale;
            float contactHeight=SoleGround(basePos+tangent*Vector3.forward*.038f);
            float stair=Mathf.Abs(contactHeight-root.position.y);
            float raise=movement*Mathf.Sin(t*Mathf.PI)*Mathf.Lerp(.118f,.294f,sprintMix);
            float stepPeak=SoleGround(basePos+tangent*Vector3.forward*.145f);
            if(!contact&&stair>.03f)raise+=Mathf.Min(.134f,stair)*Mathf.Sin(t*Mathf.PI);
            if(!contact)contactHeight=Mathf.Max(contactHeight,Mathf.Min(stepPeak,contactHeight+.137f)*Ease(0,.24f,t)*(1-Ease(.74f,1,t)));
            float y0=contactHeight+shoeLift*Mathf.Cos(angle)+pivot*Mathf.Sin(angle)+raise+.002f;
            var grounded=basePos+tangent*Vector3.forward*(shoeLift*Mathf.Sin(angle)+pivot*(1-Mathf.Cos(angle)));
            grounded.y=y0;
            float bend=side<0?.132f:.238f;
            Vector3 air=Point(side*.102f,.094f+bend+.08f*runJump+.046f*fall,side*(.123f+.124f*runJump)-.032f);
            ankle[i]=Vector3.Lerp(grounded,air,flight);
            var face=Quaternion.Slerp(tangent,root.rotation,flight);
            shoe[i]=face*Quaternion.Euler(Mathf.Lerp(degree,side<0?42:8,flight),-side*.967f,0)*bootRest[i];
            Vector3 gap=ankle[i]-bone[thigh].position;
            float reach=(Vector3.Distance(bone[thigh].position,bone[thigh+1].position)+Vector3.Distance(bone[thigh+1].position,bone[thigh+2].position))*.995f;
            float top=gap.y+Mathf.Sqrt(Mathf.Max(.001f,reach*reach-gap.x*gap.x-gap.z*gap.z));
            pelvis=Mathf.Min(pelvis,top);
        }
        float want=Mathf.Clamp(pelvis,-.149f,.0f)*(1-flight);
        pelvisCorrection=dt<=0?want:Mathf.Lerp(pelvisCorrection,want,1-Mathf.Exp(-dt*(want<pelvisCorrection?33:11)));
        if(1-flight>.94f)pelvisCorrection=Mathf.Min(pelvisCorrection,want+.003f);
        hips.position+=Vector3.up*(pelvisCorrection-.127f*crouch+.015f*flight);
        for(int i=0;i<2;i++){
            int thigh=i==0?11:20;
            Chain(thigh,thigh+1,thigh+2,root.InverseTransformPoint(ankle[i]),new Vector3(i==0?-.096f:.096f,.489f,.79f),1);
            bone[thigh+2].rotation=shoe[i];
            bone[thigh+3].localRotation=toeRest[i];
        }
        if(flight+crouch>.001f){
            float swing=Mathf.Clamp01(flight+.77f*crouch);
            Chain(8,9,10,new Vector3(-.413f,.986f+.362f*flight,.482f*flight-.157f*crouch),new Vector3(-.47f,1.034f,-.224f),swing);
            Chain(17,18,19,new Vector3(.432f,.946f+.176f*flight,-.287f*flight-.146f*crouch),new Vector3(.52f,1.141f,-.372f),swing);
        }
        // 背篓摆幅由肩膀和步频带动，起落点迟于身体。落地时重物先向下坠。
        float swingPhase=stride*Mathf.PI*2-.838f;
        packSwing=Mathf.Lerp(packSwing,Mathf.Sin(swingPhase)*movement*.648f-lean*.41f,1-Mathf.Exp(-9.81f*dt));
        float drag=.138f+movement*(.332f+.287f*Mathf.Sin(2*swingPhase))+crouch*.629f+flight*.148f;
        packDrop=Mathf.Lerp(packDrop,drag,1-Mathf.Exp(-13.111f*dt));
        body.SetBlendShapeWeight(1,100*Mathf.Clamp01(packSwing));
        body.SetBlendShapeWeight(2,100*Mathf.Clamp01(-packSwing));
        body.SetBlendShapeWeight(3,100*Mathf.Clamp01(packDrop));
    }
}
