// 逐帧蒙皮后检查三角形穿插。沿轴包围盒剪枝，窄阶段做双向线段与面测试。
#include <vector>
#include <array>
#include <cmath>
#include <algorithm>
using namespace std;
struct P {
 float x,y,z;
 float operator[](int i)const{return (&x)[i];}
 P operator-(P b)const{return {x-b.x,y-b.y,z-b.z};}
 P operator+(P b)const{return {x+b.x,y+b.y,z+b.z};}
 P operator*(float f)const{return {x*f,y*f,z*f};}
 float dot(P b)const{return x*b.x+y*b.y+z*b.z;}
 P cross(P b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
struct Box {
 P lo={1e9,1e9,1e9},hi={-1e9,-1e9,-1e9};
 void grow(P p){
    lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)};
    hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};
 }
 bool hit(const Box& b)const{
    return hi.x>=b.lo.x&&lo.x<=b.hi.x&&hi.y>=b.lo.y&&lo.y<=b.hi.y&&hi.z>=b.lo.z&&lo.z<=b.hi.z;
 }
};
struct Tri:Box {
 P a,b,c;
 int ordinal=-1;
 Tri(P x,P y,P z):a(x),b(y),c(z){grow(a);grow(b);grow(c);}
 bool clip(P p,P q)const{
    P u=b-a,v=c-a,h=(q-p).cross(v);
    float d=u.dot(h);
    if(abs(d)<1e-14f)return false;
    float s=(p-a).dot(h)/d;
    if(s<0||s>1)return false;
    P k=(p-a).cross(u);
    float t=(q-p).dot(k)/d;
    if(t<0||s+t>1)return false;
    float r=v.dot(k)/d;
    return r>0.00001f&&r<0.99999f;
 }
 bool cuts(const Tri& f)const{
    return hit(f)&&(clip(f.a,f.b)||clip(f.b,f.c)||clip(f.c,f.a)||f.clip(a,b)||f.clip(b,c)||f.clip(c,a));
 }
};
struct Node: Box{
 int i,j,l=-1,r=-1;
};
struct Tree:Box {
 vector<Tri> faces;
 vector<Node> nodes;
 int build(int i,int j){
    int where=nodes.size();nodes.emplace_back();
    Node n;n.i=i;n.j=j;
    for(int k=i;k<j;k++){n.grow(faces[k].lo);n.grow(faces[k].hi);}
    if(j-i>12){
      P s=n.hi-n.lo;int axis=(s.y>s.x?1:0);if(s.z>s[axis])axis=2;
      float mid=(n.lo[axis]+n.hi[axis]);
      int h=partition(faces.begin()+i,faces.begin()+j,[&](const Tri& a){return a.lo[axis]+a.hi[axis]<mid;})-faces.begin();
      if(h<=i||h>=j)h=(i+j)/2;
      n.l=build(i,h);n.r=build(h,j);
    }
    nodes[where]=n;
    return where;
 }
 int crosses(int a,Tree& b,int j)const{
    auto& m=nodes[a];auto& n=b.nodes[j];
    if(!m.hit(n))return 0;
    if(m.l>=0&&(n.l<0||m.j-m.i>n.j-n.i))return crosses(m.l,b,j)+crosses(m.r,b,j);
    if(n.l>=0)return crosses(a,b,n.l)+crosses(a,b,n.r);
    int total=0;
    for(int i=m.i;i<m.j;i++)if(faces[i].hit(n))for(int k=n.i;k<n.j;k++)total+=faces[i].cuts(b.faces[k]);
    return total;
 }
 void prepare(const P* p,const int* f,int count){
    if(!nodes.empty())return;
    faces.reserve(count);
    for(int i=0;i<count*3;i+=3){faces.emplace_back(p[f[i]],p[f[i+1]],p[f[i+2]]);faces.back().ordinal=i/3;}
    build(0,count);
 }
};
extern "C" void inspect(const P* pos,const int* idx,int groups,const int* offsets,int pairs,const int* ids,int* out){
 vector<Tree> trees(groups);
 for(int i=0;i<groups;i++)for(int j=offsets[i]*3;j<offsets[i+1]*3;j++)trees[i].grow(pos[idx[j]]);
 for(int p=0;p<pairs;p++){
    out[p]=0;int a=ids[2*p],b=ids[2*p+1];
    if(!trees[a].hit(trees[b]))continue;
    for(int k:{a,b})trees[k].prepare(pos,idx+offsets[k]*3,offsets[k+1]-offsets[k]);
    out[p]=trees[a].crosses(0,trees[b],0);
 }
}

// 站位预检。用同一棵树检验小范围平移后的人物，第一处穿插即可淘汰。
static bool overlap_any(const Tree& t,int i,const Tri& a){
 const auto& n=t.nodes[i];
 if(!a.hit(n))return false;
 if(n.l>=0)return overlap_any(t,n.l,a)||overlap_any(t,n.r,a);
 for(int k=n.i;k<n.j;k++)if(a.cuts(t.faces[k]))return true;
 return false;
}
extern "C" void candidates(const P* env,int ne,const P* pts,const int* tri,int nt,const P* locations,int nc,int* ok){
 Tree world;
 vector<int> ids(ne*3);
 for(int i=0;i<ne*3;i++)ids[i]=i;
 if(ne==0)return;
 world.prepare(env,ids.data(),ne);
 for(int i=0;i<nc;i++)if(ok[i]){
   auto p=locations[i];
   for(int j=0;j<nt;j++){
     auto f=tri+3*j;
     if(overlap_any(world,0,Tri(pts[f[0]]+p,pts[f[1]]+p,pts[f[2]]+p))){
        ok[i]=0; break;
     }
   }
 }
}
// 输出发生穿插的人物三角面序号，供区分脚底踩地、袖口碰柱、身体穿进船板等情况。
static void find_contact(const Tree& a,int i,const Tree& b,int j,int* marks){
 const auto& m=a.nodes[i];const auto& n=b.nodes[j];
 if(!m.hit(n))return;
 if(m.l>=0&&(n.l<0||m.j-m.i>n.j-n.i)){
   find_contact(a,m.l,b,j,marks);find_contact(a,m.r,b,j,marks);return;
 }
 if(n.l>=0){find_contact(a,i,b,n.l,marks);find_contact(a,i,b,n.r,marks);return;}
 for(int r=m.i;r<m.j;r++){
   auto& tri=a.faces[r];
   if(marks[tri.ordinal]||!tri.hit(n))continue;
   for(int k=n.i;k<n.j;k++)if(tri.cuts(b.faces[k])){marks[tri.ordinal]=1;break;}
 }
}
extern "C" void contacts(const P* pos,const int* af,int na,const int* bf,int nb,int* marks){
 if(na<=0||nb<=0)return;
 Tree a,b;a.prepare(pos,af,na);b.prepare(pos,bf,nb);
 find_contact(a,0,b,0,marks);
}
// 把相邻表面归为一组，单独列出没有依附身体的几何片。
// 三角形内的点天然相连。独立物件通过小于阈值的点对传递连通性。
#include <unordered_map>
#include <numeric>
extern "C" void islands(const P *pos,int verts,const int *idx,int count,float radius,int* label){
 iota(label,label+verts,0);
 vector<int> size(verts,1);
 auto find=[&](int i){
   while(label[i]!=i){label[i]=label[label[i]];i=label[i];}
   return i;
 };
 auto link=[&](int a,int b){
   a=find(a);b=find(b);
   if(a==b)return;
   if(size[b]>size[a])swap(a,b);
   size[a]+=size[b];label[b]=a;
 };
 vector<bool> used(verts);
 for(int i=0;i<count*3;i+=3){
   for(int k=0;k<3;++k)used[idx[i+k]]=true;
   link(idx[i],idx[i+1]);link(idx[i],idx[i+2]);
 }
 using K=long long;
 unordered_map<K,int> map;
 float s=radius/sqrtf(3.01f);
 const K a=1,b=1LL<<18,c=1LL<<36;
 for(int i=0;i<verts;++i)if(used[i]){
    P p=pos[i];
    K k=(K)floor(p.x/s)*a+(K)floor(p.y/s)*b+(K)floor(p.z/s)*c;
    auto r=map.emplace(k,i);
    if(!r.second)link(r.first->second,i);
 }
 for(auto e:map)for(int i=0;i<3;++i)for(int j=-2;j<3;++j)for(int k=-2;k<3;++k){
   if((i==0&&j<0)||(i==0&&j==0&&k<=0))continue;
   auto x=map.find(e.first+i*a+j*b+k*c);
   if(x==map.end())continue;
   P d=pos[x->second]-pos[e.second];if(d.dot(d)<radius*radius)link(e.second,x->second);
 }
 for(int i=0;i<verts;++i)label[i]=used[i]?find(i):-1;
}
static float dist2(P v){return v.dot(v);}
static float seg(P p,P a,P b){
 P d=b-a;
 return dist2(p-a-d*clamp((p-a).dot(d)/max(1.e-21f,d.dot(d)),0.f,1.f));
}
static float point_triangle(P p,P a,P b,P c){
 P h=(b-a).cross(c-a);
 if(h.dot(h)>1.e-21f && h.dot((b-a).cross(p-a))>=0 && h.dot((c-b).cross(p-b))>=0 && h.dot((a-c).cross(p-c))>=0)
   return powf((p-a).dot(h),2)/h.dot(h);
 return min(seg(p,a,b),min(seg(p,b,c),seg(p,c,a)));
}
static float box_distance(P p,const Box& b){
 float d=0;
 for(int j=0;j<3;++j){float t=p[j]-clamp(p[j],b.lo[j],b.hi[j]);d+=t*t;}
 return d;
}
static float nearest(P p,const Tree& tree,int index,float r){
 const auto& n=tree.nodes[index];
 if(box_distance(p,n)>r)return r;
 if(n.l>=0){
    r=min(r,nearest(p,tree,n.l,r));
    return min(r,nearest(p,tree,n.r,r));
 }
 for(int i=n.i;i<n.j;++i){
   auto& t=tree.faces[i];
   if(box_distance(p,t)<=r)r=min(r,point_triangle(p,t.a,t.b,t.c));
 }
 return r;
}
extern "C" float gap(const P* p,const int* ia,int na,const int* ib,int nb){
 float r=4.f;
 for(int side=0;side<2;side++){
    Tree t;t.prepare(p,ia,na);
    for(int i=0;i<nb*3;i++)r=nearest(p[ib[i]],t,0,r);
    swap(ia,ib);swap(na,nb);
 }
 return sqrtf(r);
}

// 同一层连续皮肤内，只比较不共顶点的面。记录被两块互不相邻表面同时占据的区域。
static void selfcheck(const Tree& t,int left,int right,const int* tri,int* result,int& n,int cap){
 const Node& a=t.nodes[left];
 const Node& b=t.nodes[right];
 if(!a.hit(b))return;
 if(left==right&&a.l>=0){
    selfcheck(t,a.l,a.l,tri,result,n,cap);selfcheck(t,a.l,a.r,tri,result,n,cap);selfcheck(t,a.r,a.r,tri,result,n,cap);
    return;
 }
 if(a.l>=0&&(b.l<0||a.j-a.i>b.j-b.i)){
    selfcheck(t,a.l,right,tri,result,n,cap);
    selfcheck(t,a.r,right,tri,result,n,cap);return;
 }
 if(b.l>=0){
    selfcheck(t,left,b.l,tri,result,n,cap);
    selfcheck(t,left,b.r,tri,result,n,cap);return;
 }
 for(int i=a.i;i<a.j;i++)for(int j=(left==right?i+1:b.i);j<b.j;j++){
   auto& x=t.faces[i];auto& y=t.faces[j];
   if(!x.hit(y))continue;
   auto u=tri+3*x.ordinal,v=tri+3*y.ordinal;
   if(u[0]==v[0]||u[0]==v[1]||u[0]==v[2]||u[1]==v[0]||u[1]==v[1]||u[1]==v[2]||u[2]==v[0]||u[2]==v[1]||u[2]==v[2])continue;
   if(x.cuts(y)){
     if(n<cap){result[n*2]=x.ordinal;result[n*2+1]=y.ordinal;}n++;
   }
 }
}
extern "C" int folds(const P* p,const int* tri,int count,int* out,int cap){
 if(count==0)return 0;
 Tree t;t.prepare(p,tri,count);
 int n=0;selfcheck(t,0,0,tri,out,n,cap);return n;
}
