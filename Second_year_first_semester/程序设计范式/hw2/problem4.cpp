#include <iostream>
#include <limits>
#include <cmath> 
using namespace std;

#define MAX_N_LEN 1000000
#define RESULT_LEN 20 //2的二十次

bool if_range_right(int &k)
{
    int k_dec = 0, i = 0;
    
    // 确保 k 是一个六进制数，逐位处理
    while (k > 0) {
        int num = k % 10; // 取出最后一位
        if (num > 5)
            return true; // 如果有六进制数位大于5，返回false
        k_dec += num * pow(6, i);
        k /= 10; // 移除最后一位
        i++;
    }
    
    // 检查 k_dec 是否超过最大长度
    if (k_dec > MAX_N_LEN)
        return true; // 超过范围返回false
    
    k = k_dec;
    return false; // 在范围内返回true
}

void dec_to_m(int m, int k)
{
    int result[RESULT_LEN];
    int i;
    for(i = 0; k > 0; i++){
        result[i] = k % m;
        k = k / m;
    }
    while(i >= 0){
        if(result[i] < 10)
            cout << result[i];
        else{
            switch (result[i])
            {
            case 10:
                cout << 'A';
                break;
            case 11:
                cout << 'B';
                break;
            case 12:
                cout << 'C';
                break;                
            case 13:
                cout << 'D';
                break;
            case 14:
                cout << 'E';
                break;
            case 15:
                cout << 'F';
                break;
            case 16:
                cout << 'G';
                break;
            case 17:
                cout << 'H';
                break;
            case 18:
                cout << 'I';
                break;
            case 19:
                cout << 'J';
                break;
            default:
                break;
            }
        }
        i--;
    }
}

int main()
{
    cout << "请输入整数m（2-20）和数字串k（六进制数），将k转换为m进制的数" << endl;
retry:
    int m, k;
    cin >> m >> k;
    if(cin.fail() || if_range_right(k) || m < 2 || m > 20 || k < 0){
        cout << "输入错误，请重新输入" << endl;
        cin.clear();
        cin.ignore(numeric_limits<streamsize>::max(), '\n');
        goto retry;
    }

    dec_to_m(m,k);

    return 0;
}