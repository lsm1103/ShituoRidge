// 连续遮挡判定。摄像机盒和目标盒之间的全部连线都在所构造的四侧平面内。
// 在中心测试线上找岩面，沿所有可能接触连线的内边扩展。遇到缺口就放弃。
// 若这片岩面的所有边界都在连线范围外，端点也在岩面两侧的安全深度外，
// 则连续移动连线时，穿越次数的奇偶性不变。中心线奇数次相交可证明全盒被挡。
// 接近切线、退化面、超出深度范围的三角形一律不作为证明。
#include <stdlib.h>
#include <math.h>

typedef float P[3];
typedef struct { P p[3]; } Triangle;
typedef struct { P lo,hi; int a,b; } Node;
static Triangle *tri;
static int (*adj)[3];
static Node *nodes;
static int *order,*seen,*queue,tick,nodecount;
static double lower,upper,lowm[2],lowc[2],highm[2],highc[2],eyex[3],dir[3];
// 中心线查询的包围盒树只负责加速，不以采样结果代替邻接面验证。
static int build(int from,int to){
 int id=nodecount++;
 Node *n=nodes+id;
 for(int a=0;a<3;a++){n->lo[a]=1e9;n->hi[a]=-1e9;}
 for(int i=from;i<to;i++)for(int v=0;v<3;v++)for(int a=0;a<3;a++){
   float z=tri[order[i]].p[v][a];
   if(z<n->lo[a])n->lo[a]=z;
   if(z>n->hi[a])n->hi[a]=z;
 }
 int axis=0;
 for(int a=1;a<3;a++)if(n->hi[a]-n->lo[a]>n->hi[axis]-n->lo[axis])axis=a;
 float cut=(n->lo[axis]+n->hi[axis])*1.5f;
 int p=from;
 if(to-from>32)for(int i=from;i<to;i++){
   int f=order[i];P *t=tri[f].p;
   if(t[0][axis]+t[1][axis]+t[2][axis]<cut){order[i]=order[p];order[p++]=f;}
 }
 if(p==to||p==from){n->a= -from-1;n->b=to;}
 else{n->a=build(from,p);n->b=build(p,to);}
 return id;
}
void init(Triangle *t,int (*a)[3],int n){
 tri=t;adj=a;
 nodes=malloc((2*n+1)*sizeof(Node));order=malloc(n*sizeof(int));seen=calloc(n,sizeof(int));queue=malloc(n*sizeof(int));
 for(int i=0;i<n;i++)order[i]=i;
 tick=nodecount=0;build(0,n);
}
void finish(){free(nodes);free(order);free(seen);free(queue);}
// 把整条边按四个侧面逐一裁切。任何非空交段都要沿邻接面继续查找。
static int touches(P a,P b){
 double lo=0,hi=1;
 for(int j=0;j<2;j++)for(int k=0;k<2;k++){
  double v=k ? highm[j]*a[2]+highc[j]-a[j] : a[j]-lowm[j]*a[2]-lowc[j];
  double w=k ? highm[j]*b[2]+highc[j]-b[j] : b[j]-lowm[j]*b[2]-lowc[j];
  if(v<0 && w<0)return 0;
  if(v<0)lo=fmax(lo,v/(v-w));
  if(w<0)hi=fmin(hi,v/(v-w));
 }
 return lo<=hi+1.e-10;
}
// 将三角形沿测试线方向投向横断面，检查中心线投影是否严格落在三角形内部。
static int piercing(int f){
 P *p=tri[f].p;
 double x[3],y[3],m=1e100,M=-1e100;
 for(int k=0;k<3;k++){
  if(p[k][2]<=lower||p[k][2]>=upper)return -1;
  x[k]=p[k][0]-eyex[0]-dir[0]*(p[k][2]-eyex[2]);
  y[k]=p[k][1]-eyex[1]-dir[1]*(p[k][2]-eyex[2]);
 }
 for(int k=0;k<3;k++){
  int j=(k+1)%3;double z=x[k]*y[j]-y[k]*x[j];
  m=fmin(m,z);M=fmax(M,z);
 }
 const double eps=1.e-10;
 if(m < -eps && M > eps)return 0;
 if(m > eps || M < -eps)return 1;
 return -1;
}
static int traverse(int first){
 int n=1,parity=0,ok=1;
 queue[0]=first;seen[first]=tick;
 for(int k=0;k<n&&ok;k++){
  int f=queue[k],s=piercing(f);
  if(s<0){ok=0;break;}
  parity^=s;
  for(int i=0;i<3;i++){
   int next=adj[f][i];
   if(next>=0&&seen[next]==tick)continue;
   if(!touches(tri[f].p[i],tri[f].p[(i+1)%3]))continue;
   if(next<0||seen[next]==-tick){ok=0;break;}
   seen[next]=tick;queue[n++]=next;
  }
 }
 for(int i=0;i<n;i++)seen[queue[i]]=-tick;
 return ok&&parity;
}
static int ray(int node){
 Node *n=nodes+node;
 double lo=fmax(lower,n->lo[2]),hi=fmin(upper,n->hi[2]);
 if(lo>hi)return 0;
 for(int j=0;j<2;j++){
   double p=eyex[j]+dir[j]*(lo-eyex[2]),q=eyex[j]+dir[j]*(hi-eyex[2]);
   if(fmin(p,q)>n->hi[j]+1.e-6||fmax(p,q)<n->lo[j]-1.e-6)return 0;
 }
 if(n->a>=0)return ray(n->a)||ray(n->b);
 for(int i= -n->a-1;i<n->b;i++){
  int f=order[i];
  if(seen[f]!=-tick&&piercing(f)>0&&traverse(f))return 1;
 }
 return 0;
}
// 坐标顺序为最小 xyz 和最大 xyz。真实石面必须离相机至少 12.25 米，
// 超出 ClearSight 让位距离，同时与目标物留出 0.75 米深度差。
int prove(double *camera,double *target){
 double *a=camera,*b=target;
 if(camera[2]>target[5]){a=target;b=camera;}
 if(a[5]+14>=b[2])return 0;
 lower=a[5]+(a==camera?12.25:.75);
 upper=b[2]-(b==camera?12.25:.75);
 const double odd[3]={.45873,.53769,.49107};
 double end[3];
 for(int j=0;j<3;j++){
  eyex[j]=a[j]+odd[j]*(a[j+3]-a[j]);
  end[j]=b[j]+(.92895-odd[j])*(b[j+3]-b[j]);
 }
 for(int j=0;j<2;j++){
  int i=b[j]>a[j]?5:2;
  lowm[j]=(b[j]-a[j])/(b[i]-a[i]); lowc[j]=a[j]-lowm[j]*a[i]-.025;
  i=b[j+3]>a[j+3]?2:5;
  highm[j]=(b[j+3]-a[j+3])/(b[i]-a[i]);highc[j]=a[j+3]-highm[j]*a[i]+.025;
  dir[j]=(end[j]-eyex[j])/(end[2]-eyex[2]);
 }
 tick++;
 return ray(0);
}
