// All labeled 27-rings with LL=NN=HH=12, nine of each label, up to rotations and reflections.
// Fix site zero to L. Prune prefixes with too many cross edges or within-label edges.
#include <algorithm>
#include <array>
#include <string>
#include <map>
#include <iostream>
using namespace std;
string s(27,'L'), code="LNH";
int t[27]={}, n[3]={1,0,0}, ed[3][3]={};
map<string,int> orbits;
long long total;
bool add(int i,int j,int q) {
    int a=t[i],b=t[j];
    if(a>b)swap(a,b);
    return (ed[a][b]+=q)<=(a==b?12:6);
}
void rec(int i){
    if(i==27){
        bool ok=add(25,0,1) & add(26,0,1) & add(26,1,1);
        if(ok){
            total++;
            string k=s;
            for(int u=0;u<2;u++){
                string y=s;
                if(u)reverse(y.begin(),y.end());
                for(int j=0;j<27;j++) k=min(k,(y+y).substr(j,27));
            }
            orbits[k]++;
        }
        add(25,0,-1); add(26,0,-1);add(26,1,-1);return;
    }
    for(int a=0;a<3;a++)if(n[a]<9) {
        t[i]=a; s[i]=code[a];n[a]++;
        bool ok=add(i,i-1,1);
        if(i>=2)ok &= add(i,i-2,1);
        // Up to two additional like-colored edges per future vertex plus three closure edges.
        for(int b=0;b<3;b++) if(ed[b][b]+2*(9-n[b])+3<12)ok=false;
        if(ok)rec(i+1);
        add(i,i-1,-1);if(i>=2)add(i,i-2,-1);n[a]--;
    }
}
int main(){
    rec(1);
    cerr<<"labeled "<<3*total<<", orbits "<<orbits.size()<<"\n";
    cout<<"layout,count\n";for(auto [k,m]:orbits)cout<<k<<","<<3*m<<"\n";
}
