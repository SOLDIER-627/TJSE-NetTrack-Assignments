#include <iostream>
#include <limits>
#include <string>
using namespace std;

#define MAX_DIGIT 100

bool if_cin_good(int m, const string& a_str, int n, const string& b_str) {
    if (m < 1 || n < 1 || a_str.length() != m || b_str.length() != n)
        return false;
    return true;
}

// 把每一位储存进数组里
void trans_array(const string& a_str, const string& b_str, int a_array[], int b_array[], int len) {
    int i =  len, j = len, k = 0;
    while(i >= 2){
        a_array[i-1] = a_str[a_str.length() - 1 - k] - '0';
        i --, k ++;
    }

    k = 0;
    while(j >= 2){
        b_array[j-1] = b_str[b_str.length() - 1 - k] - '0';
        j --, k ++;
    }
}



int main() {
retry:
    cout << "请输入整数a的位数m和整数a，以及整数b的位数n和整数b" << endl;
    int m, n;
    string a_str, b_str;//字符串读入
    cin >> m >> a_str >> n >> b_str;

    if (!if_cin_good(m, a_str, n, b_str)) {
        cout << "输入错误，请重新输入" << endl;
        cin.clear();
        cin.ignore(numeric_limits<streamsize>::max(), '\n');
        goto retry;
    }

    int len = (m > n ? m : n) + 1;
    int a_array[len] = {0}, b_array[len] = {0};
    trans_array(a_str, b_str, a_array, b_array, len);

    // 结果
    int result[len] = {0};
    int carry = 0; // 进位
    int i = len;
    while (i > 0) {
        int addition = a_array[i - 1] + b_array[i - 1] + carry;
        if (addition > 9) {
            addition -= 10;
            carry = 1;
        } 
        else 
            carry = 0;
        result[i - 1] = addition;
        i--;
    }

    cout << "相加的结果为：" << endl;
    //输出
    if(result[0] != 0)
        cout << result[0];
    for(int i = 1;i < len; i++)
        cout << result[i];
    return 0;
}
