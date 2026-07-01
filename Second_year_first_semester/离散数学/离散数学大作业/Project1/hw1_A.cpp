#include <iostream>
#include <string>
using namespace std;

//函数声明
char getInputChar(const string& prompt);
bool continueOperation();
void performLogicOperations(char p, char q);

//获取用户输入的合法字符 (1或0)
char getInputChar(const string& prompt) //在函数调用时传递一个提示字符串
{
    char value;
    while (true) {
        cout << prompt;
        cin >> value;

        //检查输入是否为 '1' 或 '0'
        if ((value == '1' || value == '0') && cin.good()) {
            break;
        }
        else {
            cout << "输入值有误，请重新输入！" << endl;
            cin.clear(); //清除错误状态
            cin.ignore(1024, '\n'); //清空输入缓冲区
        }
    }
    return value;
}

// 执行逻辑运算
void performLogicOperations(char p, char q) {
    int P = p - '0', Q = q - '0'; //转换为数字 1 或 0
    cout << "逻辑联接词的运算结果如下：" << endl;
    cout << "合取：\n\tp /\\ q = " << (P && Q) << endl;
    cout << "析取：\n\tp \\/ q = " << (P || Q) << endl;
    cout << "条件：\n\tp -> q = " << ((!P) || Q) << endl;
    cout << "双条件：\n\tp <-> q = " << (((!P) || Q) && ((!Q) || P)) << endl;
}

//判断是否继续运算
bool continueOperation() {
    char r;
    while (true) {
        cout << "是否继续运算？[y/n]: ";
        cin >> r;

        if (r == 'y') {
            return true; //继续运算
        }
        else if (r == 'n') {
            return false; //退出程序
        }
        else {
            cout << "输入错误,请输入y或n：" << endl;
            cin.clear(); //清除错误状态
            cin.ignore(1024, '\n'); //清空输入缓冲区
        }
    }
}

int main() {
    char p = '2', q = '2';//初始化变量，避免未定义行为

    //欢迎标语
    cout << "***************************************" << endl;
    cout << "**                                   **" << endl;
    cout << "**        欢迎进入逻辑运算程序       **" << endl;
    cout << "**                                   **" << endl;
    cout << "***************************************" << endl;

    do {
        //获取 p 和 q 的值
        p = getInputChar("请输入p的值(1或0),以回车结束: ");
        q = getInputChar("请输入q的值(1或0),以回车结束: ");

        //执行逻辑运算
        performLogicOperations(p, q);

    } while (continueOperation()); //是否继续运算

    return 0;
}