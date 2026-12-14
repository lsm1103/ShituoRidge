using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using System.Collections.Generic;

public sealed partial class FerryWalk
{
    WharfAssets art;
    Camera eye,mirror;
    RenderTexture pool;
    Material water,glow;
    Transform wheel;
    Transform ferry,bell,tongue,pole,ledger;
    Quaternion tongueRest;
    Traveller player,heng,clerk;
    readonly List<Traveller> crowd=new List<Traveller>();
    readonly List<Traveller> onDeck=new List<Traveller>();
    readonly Vector4[] nearby=new Vector4[8];
    readonly float[] ranked=new float[8];
    static readonly Vector3 Moored=new Vector3(6.315f,0,26.41f);
    static readonly Vector3 Meeting=new Vector3(4.014f,.89f,24.36f);
    static readonly Vector3 DeskPos=new Vector3(-2.931f,.89f,15.68f);
    static readonly Vector3 BoatLight=new Vector3(.912f,1.968f,-1.306f);
    static readonly Vector3 SternLight=new Vector3(.436f,2.226f,-3.967f);
    static readonly int Tide=Shader.PropertyToID("_Tide");
    static readonly int Watch=Shader.PropertyToID("_Watch");
    static readonly int Foot=Shader.PropertyToID("_Foot");
    static readonly int Friend=Shader.PropertyToID("_Friend");
    static readonly int BoatPos=Shader.PropertyToID("_BoatPos");
    int renderWidth,renderHeight;
    void FitOutput(){
        if(renderWidth==Screen.width&&renderHeight==Screen.height)return;
        renderWidth=Screen.width;renderHeight=Screen.height;
        if(Application.isEditor)return;
        var pipe=GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
        if(pipe==null||renderHeight<=0)return;
        // 大尺寸高分屏优先保住转镜帧间隔。场景按像素预算绘制，题字和按键仍以面板原生分辨率合成。
        float pixels=Application.platform==RuntimePlatform.WebGLPlayer?1600000:2090000;
        float scale=Mathf.Clamp(Mathf.Sqrt(pixels/(renderWidth*(float)renderHeight)),.537f,1);
        if(Mathf.Abs(pipe.renderScale-scale)>.008f)pipe.renderScale=scale;
        Debug.Log($"[取景] 窗口 {renderWidth}×{renderHeight}，场景缩放 {pipe.renderScale:F3}。");
    }
    void Stage(){
        FitOutput();
        var noise=Resources.Load<TextAsset>("Scape/Weather");
        var flow=new Texture2D(512,512,TextureFormat.RGBA32,true,true){name="云气",wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Trilinear};
        flow.SetPixelData(noise.bytes,0);flow.Apply(true,true);Resources.UnloadAsset(noise);
        Shader.SetGlobalTexture("_Weather",flow);
        art=new WharfAssets();
        eye=Camera.main;
        eye.clearFlags=CameraClearFlags.Skybox;eye.farClipPlane=880;eye.nearClipPlane=.062f;
        eye.allowHDR=false;
        Shader.SetGlobalVector("_Horizon",new Vector4(.149f,.232f,.284f,1));
        Shader.SetGlobalVector("_Dust",new Vector4(.624f,.407f,.268f,1));
        var sun=new GameObject("穿云暮光",typeof(Light)).GetComponent<Light>();
        var direction=new Vector3(-.56f,.62f,.811f).normalized;
        sun.transform.rotation=Quaternion.LookRotation(-direction);
        sun.intensity=1.13f;sun.type=LightType.Directional;sun.color=new Color(1,.828f,.638f);
        sun.shadows=LightShadows.Soft;sun.shadowStrength=.931f;sun.shadowBias=.031f;sun.shadowNormalBias=.169f;
        RenderSettings.sun=sun;
        Shader.SetGlobalVector("_SunDir",direction);
        var sky=new Material(WharfAssets.LoadShader("Sky"));
        sky.SetTexture("_Evening",Resources.Load<Texture2D>("Ward/Front"));
        RenderSettings.skybox=sky;
        glow=new Material(WharfAssets.LoadShader("Breath"));
        player=new Traveller(art,0,null,Vector3.zero,0,.956f);
        player.SampleGround=Tread;
        Bell();
        BuildStage(hills);
    }
    void BuildFerry(){
        passingInk=new MaterialPropertyBlock();
        art.Build("Hechuan");
        {
            wheel=art.Build("Wheel");wheel.name="盐坊水碓";wheel.position=new Vector3(14.63f,3.108f,20.72f);
        }
        ferry=art.Build("Boat");ferry.position=Moored;
        Water();LowCloud();Flock();
        Halo(art.lamps,null,true);
        Halo(new Vector4[]{new Vector4(BoatLight.x,BoatLight.y,BoatLight.z,.82f),new Vector4(SternLight.x,SternLight.y,SternLight.z,.74f)},ferry,false);
        heng=new Traveller(art,1,ferry,new Vector3(-.875f,.621f,-2.028f),-162,1.025f);
        clerk=new Traveller(art,4,null,DeskPos,101,.989f);
        int[] passengers={6,5,7,3,5,6,3,7};
        float[] headings={-21,38,7,22,35,3,-24,25};
        for(int i=0;i<8;i++){
            float s=i%2==0?1:-1;
            var t=new Traveller(art,passengers[i],ferry,new Vector3(s*(.619f+.036f*(i%3)),.105f,-.69f+1.026f*(i/2)),headings[i],.883f+(i%3)*.028f,.937f+(i%4)*.028f);
            t.sitting=true;t.posture=i;onDeck.Add(t);
        }
        onDeck.Add(new Traveller(art,2,ferry,new Vector3(-.619f,.943f,4.119f),-77,.937f));
        void Guest(int k,float x,float z,float a,float size=1,float high=-1){
            crowd.Add(new Traveller(art,k,null,new Vector3(x,high<0?Stairs(z):high,z),a,size));
        }
        Guest(3,-5.047f,6.146f,83,.935f);
        Guest(5,-4.976f,13.216f,112,1.037f);
        Guest(2,-3.125f,18.864f,-76,.936f);
        Guest(6,-4.324f,22.556f,82,.962f);
        Guest(7,-2.512f,27.942f,147,1.011f);
        Guest(6,.285f,31.652f,-137,.991f);
        Guest(2,6.37f,42.54f,94,.98f,6.012f);
        Guest(5,13.211f,42.28f,-96,1.04f,5.784f);
        var props=art.Build("Props");
        pole=props.Find("竹篙");ledger=props.Find("修堤工钱册");
        ledgerRenderer=ledger.GetComponent<Renderer>();
        Debug.Log($"[渡口] 已载入 {art.triangles} 面，{art.lamps.Length} 盏灯，{art.paints.Count} 种材质。{SystemInfo.graphicsDeviceType} 分辨率 {Screen.width}×{Screen.height}");
    }
    void Bell(){
        bell=new GameObject("缺耳的旧铃").transform;
        var model=Instantiate(Resources.Load<GameObject>("Foundry/NightBell")).transform;
        model.SetParent(bell,false);
        Bounds box=default;bool first=true;
        foreach(var m in model.GetComponentsInChildren<MeshRenderer>()){
            if(m.name.Contains("Clapper")){tongue=m.transform;tongueRest=tongue.localRotation;}
            m.sharedMaterial=art.Paint(m.name.Contains("Clapper")?"Iron":"Bronze");
            if(first){box=m.bounds;first=false;}else box.Encapsulate(m.bounds);
        }
        float scale=.139f/box.size.x;
        model.localScale*=scale;
        model.localPosition=-(box.center+Vector3.up*(box.extents.y-.038f*box.size.x))*scale;
    }
    void Water(){
        var g=new GameObject("禾川水",typeof(MeshFilter),typeof(MeshRenderer));g.layer=4;
        var mesh=new Mesh{name="河面"};
        mesh.vertices=new Vector3[]{new Vector3(-5,0,-65),new Vector3(-5,0,141),new Vector3(45,0,141),new Vector3(45,0,-65)};
        mesh.triangles=new[]{0,1,2,0,2,3};mesh.RecalculateBounds();
        g.GetComponent<MeshFilter>().sharedMesh=mesh;
        var renderer=g.GetComponent<MeshRenderer>();renderer.shadowCastingMode=ShadowCastingMode.Off;
        water=new Material(WharfAssets.LoadShader("Water"));
        var ripples=Resources.Load<TextAsset>("Scape/Ripples");
        var waves=new Texture2D(512,512,TextureFormat.RGBA32,true,true){name="河面双层水纹",wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Trilinear,anisoLevel=3};
        waves.SetPixelData(ripples.bytes,0);waves.Apply(true,true);Resources.UnloadAsset(ripples);
        water.SetTexture("_Ripples",waves);renderer.sharedMaterial=water;
        mirror=new GameObject("实时倒影",typeof(Camera)).GetComponent<Camera>();
        mirror.clearFlags=CameraClearFlags.Skybox;mirror.cullingMask=~(1<<4);mirror.depth=eye.depth-8;mirror.nearClipPlane=.09f;mirror.farClipPlane=624;
        mirror.allowHDR=false;mirror.allowMSAA=false;
        var data=mirror.GetUniversalAdditionalCameraData();
        data.renderShadows=false;data.renderPostProcessing=false;data.requiresDepthTexture=false;data.requiresColorTexture=false;
    }
    void Reflect(){
        int size=Application.platform==RuntimePlatform.WebGLPlayer?496:796;
        float a=eye.aspect;
        int w=Mathf.Max(112,Mathf.RoundToInt(Mathf.Min(1,a)*size)),h=Mathf.Max(98,Mathf.RoundToInt(Mathf.Min(1,1/a)*size));
        if(!pool||pool.width!=w||pool.height!=h){
            if(pool){mirror.targetTexture=null;pool.Release();Destroy(pool);}
            pool=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32){name="远山与渡火",filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};
            pool.Create();mirror.targetTexture=pool;water.SetTexture("_Mirror",pool);
        }
        Vector3 p=eye.transform.position,v=eye.transform.forward;p.y=-p.y;v.y=-v.y;
        mirror.transform.SetPositionAndRotation(p,Quaternion.LookRotation(v,Vector3.up));
        mirror.fieldOfView=eye.fieldOfView;mirror.aspect=a;
    }
    void Halo(Vector4[] lamps,Transform anchor,bool fireflies){
        var g=new GameObject("灯火微尘",typeof(MeshFilter),typeof(MeshRenderer));g.transform.SetParent(anchor,false);
        var p=new List<Vector3>();var uv=new List<Vector4>();var c=new List<Color>();var tri=new List<int>();
        void Quad(Vector3 at,Color col,float s,float phase){
            int x=p.Count;
            for(int i=0;i<4;i++){
                p.Add(at);c.Add(col);uv.Add(new Vector4(i<2?-1:1,(i==1||i==2)?1:-1,s,phase));
            }
            tri.AddRange(new[]{x,x+1,x+2,x,x+2,x+3});
        }
        foreach(Vector4 a in lamps){
            Quad(a,new Color(1,.34f,.073f,.265f),1.204f*a.w,0);
            Quad(a,new Color(1,.427f,.119f,.517f),.577f*a.w,0);
        }
        if(fireflies){
            var rnd=new System.Random(3167);
            float R(float a,float b){return Mathf.Lerp(a,b,(float)rnd.NextDouble());}
            for(int i=0;i<244;i++){
                Vector3 q=new Vector3(R(-4,10),R(.48f,6.98f),R(-3,45));
                Quad(q,new Color(1,.686f,.226f,.732f),R(.019f,.053f),R(.001f,16));
            }
        }
        var mesh=new Mesh();mesh.SetVertices(p);mesh.SetUVs(0,uv);mesh.SetColors(c);mesh.SetTriangles(tri,0);mesh.RecalculateBounds();
        var box=mesh.bounds;box.Expand(4);mesh.bounds=box;g.GetComponent<MeshFilter>().sharedMesh=mesh;
        var m=g.GetComponent<MeshRenderer>();m.sharedMaterial=glow;m.shadowCastingMode=ShadowCastingMode.Off;
    }
    MaterialPropertyBlock passingInk;
    static readonly int FadeID=Shader.PropertyToID("_NearPerson");
    // 保留人物的正常投影和水中倒影，只淡开挡在主角与自由镜头之间的过路人。
    void OpenView(){
        bool free=act==Act.Street;
        var eyePoint=eye.transform.position;
        var axis=player.root.position+Vector3.up*1.02f-eyePoint;
        float inv=1f/Mathf.Max(.01f,axis.sqrMagnitude);
        void CheckPerson(Traveller t){
            var p=t.root.position+Vector3.up*(t.sitting?.641f:.936f);
            float ratio=Vector3.Dot(p-eyePoint,axis)*inv;
            float fog=0;
            if(free&&ratio>-.095f&&ratio<1){
                var off=p-eyePoint-axis*ratio;
                off.y*=.53f;
                float span=Mathf.Lerp(.986f,.731f,ratio);
                fog=(1-E(span-.311f,span,off.magnitude))*(1-E(.869f,1,ratio));
            }
            if(fog>.005f){
                passingInk.SetFloat(FadeID,fog);
                t.body.SetPropertyBlock(passingInk);
                if(t==clerk&&ledger)ledgerRenderer.SetPropertyBlock(passingInk);
            }else if(t.body.HasPropertyBlock()){
                t.body.SetPropertyBlock(null);
                if(t==clerk&&ledger)ledgerRenderer.SetPropertyBlock(null);
            }
        }
        CheckPerson(clerk);CheckPerson(heng);
        foreach(var person in crowd)CheckPerson(person);
        foreach(var person in onDeck)CheckPerson(person);
    }
    Renderer ledgerRenderer;
    void Lighting(float move){
        for(int i=0;i<ranked.Length;i++){ranked[i]=float.MaxValue;nearby[i]=Vector4.zero;}
        Vector3 center=hills?player.root.position:Vector3.Lerp(player.root.position,heng.root.position,move*.38f);
        void Set(Vector3 pos,float k){
            float d=(pos-center).sqrMagnitude/(.46f+k);
            if(d>=ranked[7])return;
            int j=7;
            while(j>0&&ranked[j-1]>d){ranked[j]=ranked[j-1];nearby[j]=nearby[j-1];j--;}
            ranked[j]=d;nearby[j]=new Vector4(pos.x,pos.y,pos.z,k);
        }
        foreach(var l in art.lamps)Set(l,l.w);
        if(!hills){
        Set(ferry.TransformPoint(BoatLight),.694f);Set(ferry.TransformPoint(SternLight),.862f);
        if(wheel)wheel.rotation=Quaternion.Euler(0,51.3f,0)*Quaternion.AngleAxis(-clockTime*10.719f,Vector3.forward);
        MoveWithWind();
        }
        Shader.SetGlobalVectorArray(Watch,nearby);Shader.SetGlobalFloat(Tide,clockTime);
        Shader.SetGlobalVector("_GameEye",eye.transform.position);
        var feet=player.root.position;
        Shader.SetGlobalVector(Foot,new Vector4(feet.x,feet.y,feet.z,act==Act.Street?1:0));Shader.SetGlobalVector(Friend,hills?new Vector3(0,-300,0):heng.root.position);
        if(hills)return;
        OpenView();
        var b=ferry.position;Shader.SetGlobalVector(BoatPos,new Vector4(b.x,b.y,b.z,move));
        Reflect();
    }
    void OnDestroy(){
        if(pool){if(mirror)mirror.targetTexture=null;pool.Release();Destroy(pool);}
    }
}
