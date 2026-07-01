#include <iostream>
#include <sstream> 

using namespace std;

#define MAX_LEN 105

int main()
{
    int price[MAX_LEN];
    int count;
    int max_price;
    string line;

retry_input: // 标记，出错时跳转到这里重新输入
    count = 0;      // 重置计数
    max_price = 0;  // 重置最大利润
    cout << "请输入每一天的利润（天数小于105天，利润用空格分隔，回车截止）：" << endl;

    //读取整行输入
    getline(cin, line);

    // 字符串流解析输入
    istringstream iss(line);
    int value;

    // 验证输入是否有效
    while (iss >> value) { 
        if (count < MAX_LEN) {
            price[count++] = value;
        } 
        else {
            break;
        }
    }

    // 检查是否遇到了无效输入
    if (iss.fail() && !iss.eof()) { // 如果输入中有非数字字符
        cout << "输入无效，包含非法字符。请重新输入。" << endl;
        goto retry_input; // 跳转回重新输入
    }
    
    // 计算最大利润
    for(int i = 0; i < count; i++) {
        for(int j = i + 1; j < count; j++) {
            if(price[j] - price[i] > max_price)
                max_price = price[j] - price[i];
        }
    }

    cout << "最大利润为：" << max_price << endl;

    return 0;
}
