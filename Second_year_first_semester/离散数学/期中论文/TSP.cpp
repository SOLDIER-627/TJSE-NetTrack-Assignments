#include <iostream>
#include <iomanip>// setw
#include <vector>
#include <limits.h>// INT_MAX
using namespace std;

#define INF INT_MAX

class Tsp {
private:
    int city_number;// 城市数量
    vector<vector<int>> distance;// 城市距离矩阵
    // process[current][visited_set] 表示：
    // 从当前城市 current 出发
    // 已经访问的城市集合为 visited_set，用二进制位表示访问状态
    vector<vector<int>> process;// 动态规划过程矩阵
    vector<vector<int>> parent;// 记录路径的父节点矩阵
    int global_min_distance = INF;// 全局最优解（上界）

public:
    Tsp(int city_number);// 构造函数
    void correct();// 矫正输入的城市代价矩阵
    void printCity();// 打印城市距离矩阵
    void getShortestDistance();// 求解最短路径（含剪枝优化）
    int tsp_dp(int current, int visited_set);// 动态规划 + 剪枝的递归实现
    void printProcess();// 打印过程矩阵
    void printPath(); // 打印路径
};

Tsp::Tsp(int city_num) : city_number(city_num) {
    cout << "请输入 " << city_number << " 个城市之间的距离矩阵：" << endl;
    // 初始化城市距离矩阵
    distance.resize(city_number, vector<int>(city_number));
    for (int i = 0; i < city_number; i++) {
        for (int j = 0; j < city_number; j++) {
            cin >> distance[i][j];
        }
    }
    process.resize(city_number, vector<int>(1 << city_number, -1));
    parent.resize(city_number, vector<int>(1 << city_number, -1));
    // 1 << city_number 是所有可能状态的总数（2^city_number）
    // 表示将二进制数 1 向左移动 city_number 位
    // 初始化为1未访问
}

// 矫正用户输入的城市代价矩阵
void Tsp::correct() {
    for (int i = 0; i < city_number; i++) {
        distance[i][i] = 0;// 自己到自己的距离为 0
    }
}

// 打印城市距离矩阵
void Tsp::printCity() {
    cout << "城市距离矩阵如下：" << endl;
    for (int i = 0; i < city_number; i++) {
        for (int j = 0; j < city_number; j++) {
            cout << distance[i][j] << " ";
        }
        cout << endl;
    }
}

// 动态规划求解 TSP 问题
void Tsp::getShortestDistance() {
    global_min_distance = tsp_dp(0, 1);// 从城市 0 出发，已访问集合为 {0}
    cout << "剪枝优化后的最短路径长度为：" << global_min_distance << endl;
    printPath();
}

// 动态规划 + 剪枝递归实现
// visited_set 表示已访问的城市集合
int Tsp::tsp_dp(int current, int visited_set) {
    // 如果所有城市都已访问过，返回到起点的代价
    if (visited_set == (1 << city_number) - 1) {// 表示所有城市已经被访问，全为1
        return distance[current][0] == 0 ? INF : distance[current][0];// distance[current][0]当前城市到起点的距离
    }
    // 子问题重复状态剪枝：如果已计算过，直接返回结果
    if (process[current][visited_set] != -1) {
        return process[current][visited_set];
    }

    int min_distance = INF;// 初始化当前最优解

    // 遍历所有未访问的城市
    // next 表示当前递归搜索中的下一步目标城市
    // (visited_set & (1 << next)) != 0：跳过已访问的城市
    // distance[current][next] == 0：跳过当前城市到目标城市不可达的分支
    for (int next = 0; next < city_number; next++) {
        if ((visited_set & (1 << next)) != 0 || distance[current][next] == 0) {
            continue;// 跳过已访问的城市或不可达城市
        }
        // 全局最优解剪枝：如果当前路径已经大于全局最优解，跳过
        // 第二项表示当前路径的代价加上递归后续路径代价的下界估计
        if (global_min_distance != INF &&
            distance[current][next] + min_distance >= global_min_distance) {
            continue;
        }
        // 递归计算下一步的路径代价
        //  不可达路径剪枝：visited_set | (1 << next)：更新已访问城市集合，标记 next 城市为已访问
        int temp_distance = distance[current][next] + tsp_dp(next, visited_set | (1 << next));
        if (temp_distance < min_distance) {
            min_distance = temp_distance;
            parent[current][visited_set] = next; // 记录路径
        }
    }
    // 记录最优解
    // 将当前状态的最优解存入 process 表，供后续重复状态直接调用
    process[current][visited_set] = min_distance;
    // 返回从当前城市出发、访问 visited_set 中城市后的最优路径代价
    return min_distance;
}

void Tsp::printPath() {
    cout << "最短路径为：" << endl;
    int current = 0;
    int visited_set = 1;
    cout << "城市 " << current;
    while (true) {
        int next = parent[current][visited_set];
        if (next == -1) break;
        cout << " -> 城市 " << next;
        visited_set |= (1 << next);
        current = next;
    }
    cout << " -> 城市 0" << endl;
}

void Tsp::printProcess() {
    cout << "动态规划过程矩阵如下：" << endl;
    cout << "状态编号:";
    for (int j = 0; j < (1 << (city_number - 1)); j++) {
        cout << setw(5) << j;
    }
    cout << endl;
    for (int i = 0; i < city_number; i++) {
        cout << "城市 " << i << ":  ";
        for (int j = 0; j < (1 << (city_number - 1)); j++) {
            cout << setw(5) << (process[i][j] == INF ? -1 : process[i][j]);
        }
        cout << endl;
    }
}

int main() {
    int city_number;
    cout << "请输入城市数量：" << endl;
    cin >> city_number;
    Tsp tsp(city_number);// 初始化 TSP 问题
    tsp.correct();// 矫正距离矩阵
    tsp.printCity();// 打印城市距离矩阵
    tsp.getShortestDistance();// 求解最短路径（剪枝优化）
    tsp.printProcess();// 打印动态规划过程矩阵
    return 0;
}
