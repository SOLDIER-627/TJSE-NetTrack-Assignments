#include <iostream>
#include <vector>
#include <stack>
#include <algorithm>
using namespace std;

// 基于动态规划的思想解决
// 对于每一行的每个元素，维护一个数组dp[i][j]，表示第i行第j个位置（包括j）上方的高度
// 1.边界条件 dp[0][j] = 0 / 1 (这个位置是黑像素就取1，白像素取0)
// 2.状态转移方程 dp[i][j] = dp[i-1][j]+1  ——（i，j）上是黑色像素
//                        = 0             ——（i，j）上是白色像素
// 3.（1）计算第i行的可构成的最大黑色矩形面积，使用单调栈的方法，维护一个单调递增的栈
//   （2）从j=0开始遍历，下标0先入栈，stack.push(j)，然后j++
//   （3）对于当前j，如果dp[i][j] > dp[i][stack.top()]，入栈stack.push(j)，然后j++
//                  如果dp[i][j] <= dp[i][stack.top()]，弹出栈顶stack.pop()元素,
//                      计算面积area[i][stack.top()]=dp[i][stack.top()] * (j - stack.top() - 1)
//   （4）遍历直到j == m（m为列数），此时弹出全部元素计算面积area[i][stack.top()]=dp[i][stack.top()] * (j - stack.top() - 1)
int main(){
    int n, m;
    cout << "请输入矩阵的行列数（n，m）：" << endl;
    cin >> n >> m;
    vector<vector<int>> matrix(n,vector<int>(m));
    cout << "请输入矩阵：" << endl;
    for(int i = 0; i < n; i++){
        for(int j = 0; j < m; j++){
            cin >> matrix[i][j];
        }
    }
    // 构建dp数组
    vector<vector<int>> dp(n,vector<int>(m,0));
    // 初始化第一行（边界条件）
    for(int j = 0; j < m; j++){
        dp[0][j] = (matrix[0][j] == 0) ? 1 : 0;
    }
    // 根据状态转移方程计算每一行
    for(int i = 1; i < n; i++){
        for(int j = 0; j < m; j++){
            if(matrix[i][j] == 0){
                dp[i][j] = dp[i-1][j] + 1;
                }
            else{
                dp[i][j] = 0;
            }
        }
    }
    // 计算最大面积
    int max_area = 0;
    for (int i = 0; i < n; i++) {
        stack<int> st;
        vector<int> heights = dp[i];
        heights.push_back(0);  // 添加哨兵元素，确保所有元素都被处理
        for (int j = 0; j <= m; j++) {  // 注意这里是 <= m，处理哨兵元素
            while (!st.empty() && heights[j] <= heights[st.top()]) {
                int current = st.top();
                st.pop();
                // 计算宽度
                int width = st.empty() ? j : j - st.top() - 1;
                int area = heights[current] * width;
                max_area = max(max_area, area);
            }
            st.push(j);
        }
    }
    cout << "最大黑色矩形面积是：" << endl << max_area << endl;
    return 0;
}