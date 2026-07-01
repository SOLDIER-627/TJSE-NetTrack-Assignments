#include <iostream>
#include <climits>
using namespace std;

// dp[i] = min(dp[i],dp[i-j^2]+1) 遍历所有的j^2<i

int dp(int n,int dp[]){
    for(int i = 1;i <= n;i ++){
        for(int j = 1;j*j <= i;j ++){
            dp[i] = min(dp[i],dp[i-j*j]+1);
        }
    }
    return dp[n];
}

int main(){
    cout << "请输入一个正整数，返回最小完全平方数和的个数：" ;
    int n;
    cin >> n;
    int array[n+1];
    // 初始化数组
    for (int i = 1; i <= n; ++i) {
        array[i] = INT_MAX; // 初始化为最大值
    }
    array[0] = 0; // 边界条件
    int result = dp(n,array); 
    cout << result << endl;
    return 0;
}