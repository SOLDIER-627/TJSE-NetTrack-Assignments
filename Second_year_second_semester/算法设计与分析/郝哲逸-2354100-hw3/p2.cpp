#include <iostream>
#include <vector>
using namespace std;

// 算总和sum，如果奇数肯定不行
// 偶数转换为是否存在一个子集的和为sum/2
// dp[i][j]：表示从前i个元素中，是否可以选出若干个数，使它们的和为j
// 对于第i个元素nums[i-1]，两种选择：1.选择 2.不选
// 1.选择：等价于前i-1个元素能不能凑出j-nums[i-1]
// 2.不选择：取决于前i-1个元素是否能凑出j
// 二者只要有一个为真即可：dp[i][j] = dp[i-1][j] || dp[i-1][j - nums[i-1]]
bool dp(vector<int>& nums) {
    int sum = 0;
    for (int num : nums) 
        sum += num;
    if (sum % 2 == 1) 
        return false;
    
    int target = sum / 2;
    int n = nums.size();
    vector<vector<bool>> dp(n + 1, vector<bool>(target + 1, false));
    
    // 初始条件：和为0时总是可以（不选任何元素）
    for (int i = 0; i <= n; ++i) 
        dp[i][0] = true;
    
    for (int i = 1; i <= n; i++) {
        for (int j = 1; j <= target; j++) {
            if (j >= nums[i-1]) {
                dp[i][j] = dp[i-1][j] || dp[i-1][j - nums[i-1]];
            } 
            else {
                dp[i][j] = dp[i-1][j];
            }
        }
    }
    return dp[n][target];
}

int main() {
    cout << "请输入数组（正整数，空格分隔）：";
    vector<int> array;
    int num;
    while (cin >> num) {
        array.push_back(num);
        if (cin.get() == '\n') break;
    }
    
    bool result = dp(array);
    cout << (result == true ? "true" : "false") << endl;
    
    return 0;
}