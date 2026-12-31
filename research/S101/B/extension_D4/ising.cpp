// S99-A: nearest-neighbour periodic ferromagnetic Ising, Wolff single cluster.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
static constexpr double pi=3.141592653589793238462643383279502884;
struct RNG {
    uint64_t s[4]; static uint64_t rotl(uint64_t x,int k){return (x<<k)|(x>>(64-k));}
    static uint64_t mix(uint64_t &x){uint64_t z=(x+=0x9e3779b97f4a7c15ULL); z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL; z=(z^(z>>27))*0x94d049bb133111ebULL; return z^(z>>31);}
    explicit RNG(uint64_t seed){for(auto &v:s)v=mix(seed);}
    uint64_t next(){auto r=rotl(s[1]*5,7)*9,t=s[1]<<17;s[2]^=s[0];s[3]^=s[1];s[1]^=s[2];s[0]^=s[3];s[2]^=t;s[3]=rotl(s[3],45);return r;}
    double unit(){return (next()>>11)*0x1.0p-53;}
    int pick(int n){uint64_t lim=UINT64_MAX-(UINT64_MAX%uint64_t(n)),x;do{x=next();}while(x>=lim);return int(x%n);}
};
struct Ising {
    int D,L,N,B;
    vector<array<int,10>> near;
    vector<array<int,5>> xcoord;
    vector<int8_t> spin;
    vector<int> mark,cluster,layer;
    vector<double> sine,cosine;
    int epoch=0; int64_t E=0,M=0;
    RNG rng; double p, beta_h;
    Ising(int d,int l,double beta,uint64_t seed,int start,double h):D(d),L(l),N(1),B(2*d),rng(seed),p(-expm1(-2*beta)),beta_h(beta*h){
        if(D<2||D>5||L<2||L>64||!(beta>=0))throw runtime_error("arguments");
        for(int j=0;j<D;++j) N*=L;
        near.resize(N);xcoord.resize(N);spin.resize(N);mark.assign(N,0);cluster.reserve(N);layer.assign(D*L,0);
        sine.resize(L);cosine.resize(L);for(int x=0;x<L;++x){sine[x]=sin(2*pi*x/L);cosine[x]=cos(2*pi*x/L);}
        for(int i=0;i<N;++i){
            int stride=1;
            for(int d=0;d<D;++d){
                int x=(i/stride)%L;xcoord[i][d]=x;
                near[i][2*d]=x==L-1?i-(L-1)*stride:i+stride;
                near[i][2*d+1]=x==0?i+(L-1)*stride:i-stride;
                stride*=L;
            }
            spin[i]=start==0?((rng.next()&1)?1:-1):start;
        }
        for(int i=0;i<N;++i){M+=spin[i]; for(int d=0;d<D;++d){E-=spin[i]*spin[near[i][2*d]];layer[d*L+xcoord[i][d]]+=spin[i];}}
        audit();
    }
    int update(){
        if(++epoch>=INT32_MAX)throw runtime_error("epoch overflow");
        cluster.clear();int s=rng.pick(N),old=spin[s];cluster.push_back(s);mark[s]=epoch;
        for(size_t q=0;q<cluster.size();++q){
            int i=cluster[q]; const auto& ns=near[i];
            for(int j=0;j<B;++j){
                int k=ns[j];
                if(mark[k]!=epoch&&spin[k]==old&&rng.unit()<p){mark[k]=epoch;cluster.push_back(k);}
            }
        }
        // Ghost spin fixed +1: aligned cluster connected to ghost cannot flip.
        if(beta_h>0 && old>0 && rng.unit() < -expm1(-2*beta_h*cluster.size()))return int(cluster.size());
        int change=-2*old;
        for(int i:cluster){
            for(int j=0;j<B;++j){int k=near[i][j];if(mark[k]!=epoch)E+=2*old*spin[k];}
            spin[i]=-old;
            for(int d=0;d<D;++d)layer[d*L+xcoord[i][d]]+=change;
        }
        M+=int64_t(change)*int64_t(cluster.size());
        return int(cluster.size());
    }
    double sf() const {
        double q=0;
        for(int d=0;d<D;++d){
            double a=0,b=0;for(int x=0;x<L;++x){a+=layer[d*L+x]*cosine[x]; b+=layer[d*L+x]*sine[x];}
            q+=a*a+b*b;
        }
        return q/(double(D)*N);
    }
    void audit() const {
        int64_t e=0,m=0;vector<int> lay(D*L);
        for(int i=0;i<N;++i){
            if(abs(int(spin[i]))!=1)throw runtime_error("spin");
            m+=spin[i];
            for(int d=0;d<D;++d){e-=spin[i]*spin[near[i][2*d]];lay[d*L+xcoord[i][d]]+=spin[i];}
        }
        if(E!=e||M!=m||lay!=layer)throw runtime_error("incremental mismatch");
    }
};
int main(int argc,char **argv){
    // D L beta unsigned_seed init(0 iid,1 up,-1 down) burn stride observations path
    if(argc!=11){cerr<<"D L beta seed init burn stride observations path field\n";return 2;}
    int D=stoi(argv[1]),L=stoi(argv[2]),init=stoi(argv[5]),burn=stoi(argv[6]),stride=stoi(argv[7]),obs=stoi(argv[8]);
    if(burn<0||stride<1||obs<1||abs(init)>1)return 2;
    Ising g(D,L,stod(argv[3]),stoull(argv[4]),init,stod(argv[10]));
    ofstream f(argv[9]); if(!f)return 2; f<<"t,E,M,S_kmin,cluster_size\n";f<<setprecision(17);
    for(int i=0;i<burn;++i)g.update();
    g.audit();
    for(int i=0;i<obs;++i){
        int c=0;for(int j=0;j<stride;++j)c=g.update();
        if(i%128==0||i==obs-1)g.audit();
        f<<i<<","<<double(g.E)/g.N<<","<<double(g.M)/g.N<<","<<g.sf()<<","<<c<<"\n";
    }
    return f.good()?0:3;
}
