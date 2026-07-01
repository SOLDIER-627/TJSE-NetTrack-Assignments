#include <iostream>
#include <cstring>

using namespace std;

#define MAX_LEN 114514 // 定义最长字符数

int input_string(char input[]) {
    // 读取输入
    int last = 0, c;  
    while (last < MAX_LEN - 1 && (c = getchar()) != EOF && c != '\n') {
        input[last++] = c;
    }
    input[last] = '\0'; // 添加字符串结束符
    return last;
}

bool is_palindrome(char input[], int left, int right) {
    while (left < right) {
        if (input[left] != input[right]) {
            return false;
        }
        left++;
        right--;
    }
    return true;
}

bool judge(char input[], int len) {
    int left = 0, right = len - 1;

    while (left < right) {
        if (input[left] != input[right]) {
            //删除左边或右边的一个字符
            return is_palindrome(input, left + 1, right) || is_palindrome(input, left, right - 1);
        }
        left++;
        right--;
    }

    //遍历到最后，说明原字符串本身是回文
    if(len % 2 == 1)
        return true;
    else
        return false;
    
}

int main() {
    cout << "请输入非空字符串" << endl 
         << "如果可以删除一个字符变成回文串，输出True，否则输出False" << endl;

    char input[MAX_LEN];
    int len = input_string(input);

    if (judge(input, len)) 
        cout << "True" << endl;
    else 
        cout << "False" << endl;
    

    return 0;
}

