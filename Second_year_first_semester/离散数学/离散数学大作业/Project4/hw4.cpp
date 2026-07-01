#include <iostream>
#include <vector>
#include <algorithm> // 算法

using namespace std;

// 1.边排序 权值从小到大
// 2.选择边 逐一选择，不形成回路且连通不同连通分量
// 3.停止 当边数等于n-1

// 定义边结构体
struct Edge{
    int u,v,weight;// 顶点u v和权值
    Edge(int a,int b,int w):u(a),v(b),weight(w){}
};

// 并查集类
class UnionFind{
public:
    // parent记录父节点，rank记录树高度
    vector<int> parent,rank;
    UnionFind(int n){
        parent.resize(n);
        rank.resize(n,0);
        for(int i = 0;i < n;i++)
            parent[i] = i;// 初始的父节点都是自己
    }
    // 查找函数，返回节点的根节点
    int find(int x){
        if(parent[x] != x){
            parent[x] = find(parent[x]);
        }
        return parent[x];
    }    
    // 合并函数，按秩合并优化，将两个不同的根节点合并
    void unite(int x,int y){
        int root_x = find(x);
        int root_y = find(y);
        if(root_x != root_y){// x y的更节点不同，不在一个连通分量，合并
            // 按秩合并，选择较小的树作为较大树的子树，确保树高度小，提高查找效率
            if(rank[root_x] > rank[root_y])
                parent[root_y] = root_x;
            else if(rank[root_y] > rank[root_x])
                parent[root_x] = root_y;
            else{
                // 注意只有相等的情况才会增加树的高度
                parent[root_y] = root_x;
                rank[root_x]++;
            }
        }
    }
};

int main()
{
    // 顶点和边数目
    int v_num,e_num;
    while(1){
        cout << "请依次输入顶点和边的数目，空格分隔（输入0 0结束）：";
        cin >> v_num >> e_num;
        if(cin.fail() || v_num < 0 || e_num < 0){
            cout << "输入错误，请重新输入" << endl;
            cin.clear();
            cin.ignore(1024,'\n');
            continue;
        }
        break;
    }
    if(v_num == 0 && e_num == 0)
        return 0;

    vector<Edge> edges;

    //输入每条边：两个顶点+权重
    cout << "请输入两条边的节点序号以及他们的权值（注意序号从1开始）：" << endl;
    for(int i = 0; i < e_num; i++){
        int u,v,w;
        while(1){
            cin >> u >> v >> w;
            if(cin.fail() || v_num < 0 || e_num <0){
                cout << "输入错误，请重新输入这条边" << endl;
                cin.clear();
                cin.ignore(1024,'\n');
                continue;
            }
            edges.push_back(Edge(u-1,v-1,w));// 注意序号从1开始
            break;
        }
    }
    // 按照权值从小到大排序
    sort(edges.begin(),edges.end(),[](Edge &a,Edge &b){
        return a.weight < b.weight;
    });

    UnionFind uf(v_num);// 创建顶点数量大小的并查集
    vector<Edge> result;// 储存结果

    // Kruskal算法 选边
    for(auto &edge : edges){
        // 判断这两个端点是否在同一连通分量
        if(uf.find(edge.u) != uf.find(edge.v)){
            uf.unite(edge.u,edge.v);// 合并
            result.push_back(edge);
        }
    }

    // 输出结果
    int total_cost = 0;
    cout << "最小生成树包含的边为：" << endl;
    for(auto &edge:result){
        cout << edge.u + 1 << "-" << edge.v + 1 << " 权值：" << edge.weight << endl;
        total_cost += edge.weight;
    }
    cout << "最小生成树的总权值是：" << total_cost << endl;
    return 0;
}
