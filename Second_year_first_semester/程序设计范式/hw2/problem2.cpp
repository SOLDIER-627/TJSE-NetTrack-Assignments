#include <iostream>
#include <limits>
using namespace std;

int main()
{
    cout << "请输入密码箱的提示数字n" << endl;
retry:
    int input;
    cin >> input;
    if(cin.fail() || input < 1){
        cout << "输入提示数字n错误，请重新输入" << endl;
        cin.clear();
        cin.ignore(numeric_limits<streamsize>::max(), '\n');
        goto retry;
    }
    
    //偶数 0 2 4 6 8
    //奇数 2 3 5 7

    int num;
    if(input % 2 == 1)
        num = (input / 2 + 1) * 5 + input / 2 * 4;
    else 
        num = (input / 2 + 1) * 5 + input / 2 * 4;
    
    cout << "长度为" << input << "且为毛哥数的数字串个数有 " << num << " 个" << endl;

}