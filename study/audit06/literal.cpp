// Scalar audit. One task per stdin stream, one policy at a time, one question
// at a time. Global model indices 0..9 and 10..19 identify the two pools.
#include <array>
#include <cassert>
#include <iostream>
#include <algorithm>
#include <iomanip>
#include <string>
#include <vector>
#include <cstdint>
using namespace std;
using Mask=uint32_t;
using Q=array<uint8_t,21>;
using Panel=array<Mask,2>;
using Val=array<int,5>;
using Marks=array<int,20>;
constexpr int R=64;
constexpr int T=10;
constexpr int K=20;
using Draw=array<array<uint16_t,K>,T>;
using Priority=array<array<uint8_t,20>,T>;
using Random=array<Panel,T>;
using Track=array<Panel,T>;
template<typename U>
void readblock(vector<U>& vals){cin.read(reinterpret_cast<char*>(vals.data()),vals.size()*sizeof(U));assert(cin);}
inline Val ballot(Mask seats,const Q& q) {
    int counts[5]={},best=0,ties=0;
    while(seats){
        int i=__builtin_ctz(seats);seats&=seats-1;
        int c=++counts[q[i]];
        if(c>best)best=c,ties=1;
        else if(c==best)++ties;
    }
    assert(best>0 && ties>=1 && ties<=5 && 60%ties==0);
    Val d;
    for(int i=0;i<5;++i)d[i]=(counts[i]==best ? 60/ties:0);
    return d;
}
inline Mask select(const Marks& m,const array<uint8_t,20>& priority,int g){
    int rank[10];
    for(int i=0;i<10;++i)rank[i]=10*g+i;
    sort(rank,rank+10,[&](int a,int b){return m[a]==m[b]?priority[a]>priority[b]:m[a]>m[b];});
    Mask elected=0;for(int i=0;i<5;++i)elected|=1u<<rank[i];
    assert(__builtin_popcount(elected)==5);return elected;
}
int main(int argc,char**argv){
    assert(argc==3);
    int N=stoi(argv[1]),B=stoi(argv[2]),M=B*R;
    vector<Q> answers(N);vector<Draw> draws(M);vector<Priority> priority(M);vector<Random> rolls(M);
    readblock(answers);readblock(draws);readblock(priority);readblock(rolls);
    Panel all={1023u,1023u<<10},top={31u,31u<<10};
    vector<string> keys;
    for(char src:string("ERPHG"))for(char a:string("CS"))for(char mem:string("15"))keys.push_back(string{a,src,mem});
    for(auto k:{"CF","SF","base_random","base_top","base_all"})keys.push_back(k);
    for(char a:string("SLC"))for(char src:string("ER"))for(char mem:string("15"))keys.push_back(string{a,'4',src,mem});
    vector<vector<Track>> origins(4,vector<Track>(M));
    for(auto name:keys){
        bool base=name[0]=='b',freeze=name.size()==2,bridge=name.size()==4;
        bool cross=name[0]=='C',erase=name[0]=='L';
        char src=freeze?'P':name[bridge?2:1];bool memory=freeze||name.back()=='5';
        int route=2*int(cross)+int(memory);
        for(int b=0;b<B;++b){
            long long ok=0,own=0,judge=0,square=0,tieq=0;
            int people=name=="base_all"?10:5;
            for(int rep=0;rep<R;++rep){
                int z=b*R+rep;
                Panel seats=rolls[z][0];Marks counts{},marks{};
                for(int t=0;t<T;++t){
                    if(base)seats=name=="base_random"?rolls[z][t]:(name=="base_top"?top:all);
                    if(!bridge && src=='E')origins[route][z][t]=seats;
                    if(!memory)marks.fill(0);
                    bool changing=!base && !(freeze && t>=5);
                    for(int g=0;g<2;++g){
                        int other=cross?1-g:g;
                        auto ref=seats[other];
                        if(src=='P')ref=all[other];
                        if(src=='R')ref=rolls[z][t][other];
                        if(src=='H')ref=top[other];
                        if(src=='G' && t>0)ref=origins[route][((b+B-1)%B)*R+rep][t][other];
                        if(changing && cross)assert((ref&all[g])==0);
                        if(changing && !cross && src=='E')assert(ref==seats[g]);
                        if(t>=5)for(int j=10*g;j<10*g+10;++j)counts[j]+=(seats[g]>>j)&1;
                        for(auto item:draws[z][t]){
                            assert(item<N);const Q& q=answers[item];int truth=q[20];
                            if(t>=5){
                                auto v=ballot(seats[g],q);
                                ok+=v[truth];tieq+=(*max_element(v.begin(),v.end())<60);
                                for(Mask p=seats[g];p;p&=p-1)own+=q[__builtin_ctz(p)]==truth;
                            }
                            if(!changing)continue;
                            if(!bridge){
                                auto v=ballot(ref,q);
                                if(t>=5)judge+=v[truth];
                                for(int j=g*10;j<g*10+10;++j)marks[j]+=v[q[j]];
                            }else{
                                // Average of 5 leave-one-out subpanels. For L4 a
                                // member is scored only by the four other people.
                                for(Mask p=ref;p;p&=p-1){
                                    int gone=__builtin_ctz(p);
                                    auto v=ballot(ref^(1u<<gone),q);
                                    for(int j=g*10;j<g*10+10;++j){
                                        int weight=erase && ((ref>>j)&1)?5*(j==gone):1;
                                        marks[j]+=weight*v[q[j]];
                                    }
                                }
                            }
                        }
                    }
                    // Both pools have scored their respective ten candidates.
                    if(changing)seats={select(marks,priority[z][t],0),select(marks,priority[z][t],1)};
                }
                for(int x:counts)square+=x*x;
            }
            double items=R*2.*5.*K;
            cout<<setprecision(15)<<b<<','<<name<<','<<ok/(60*items)<<','<<own/(people*items)<<','<<judge/(60*items)<<','<<square/(R*2.*25*people*people)<<','<<tieq<<'\n';
        }
    }
}
