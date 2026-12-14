from pathlib import Path
code=Path('simulate.cpp').read_text().replace('constexpr int N=27;', 'constexpr int N=81;').replace('return D/9;', 'return D/27;').replace('line.substr(0,27)','line.substr(0,N)')
Path('large.cpp').write_text(code)
code=code.replace('RNG &g,bool reply)', 'RNG &g,bool reply,const vector<int>& adj)').replace('int j=(i+N+(d<2?d-2:d-1))%N;', 'int j=adj[4*i+d];').replace('vector<string> s;string line;', 'vector<string> s;vector<vector<int>> net;string line;').replace('s.push_back(line.substr(0,N));','{s.push_back(line.substr(0,N));istringstream input(line.substr(N));net.emplace_back(4*N);for(int &u:net.back())if(!(input>>u))return 2;}').replace('trial(s[k],g,reply)','trial(s[k],g,reply,net[k])').replace('os<<s[k]<<','os<<k<<')
Path('graph.cpp').write_text(code)
