#include <iostream>
#include <vector>
using namespace std;

// 每层选完且遍历完成后回溯
void solution(int start, int n, int k, vector<int>& row, vector<vector<int>>& result) {
    // 如果当前数组长度等于k，添加到result
    if (row.size() == k) {
        result.push_back(row);
        return;
    }
    // 从start开始遍历
    for (int i = start; i <= n; i++) {
        row.push_back(i);
        solution(i + 1, n, k, row, result); // 递归选择下一个数字
        row.pop_back();
    }
}

// 输出结果
void print(const vector<vector<int>>& result) {
    cout << "[";
    for (size_t i = 0; i < result.size(); i++) {
        cout << "[";
        for (size_t j = 0; j < result[i].size(); j++) {
            cout << result[i][j];
            if (j < result[i].size() - 1) 
            cout << ",";
        }
        cout << "]";
        if (i < result.size() - 1) 
            cout << ", ";
    }
    cout << "]" << endl;
}

int main() {
    int n, k;
    cin >> n >> k;
    // 生成所有组合储存在result
    vector<vector<int>> result;
    // 存储一行的结果
    vector<int> row;
    // 从前依次往后递归
    solution(1, n, k, row, result);
    // 输出结果
    print(result);
    return 0;
}