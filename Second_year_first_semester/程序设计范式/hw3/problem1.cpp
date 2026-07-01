//注：本作业vscode编写，g++编译运行，结果有出入请谅解
#include <iostream>
#include <vector>
#include <string>
#include <sstream>
#include <map>
using namespace std;

#define MAX_NUMS_LENTH 1000000

bool if_appear_repeatedly(const vector<int> nums)
{
    map <int,int> count;//储存出现次数
    for(int num : nums) //用num遍历nums
    {
        count[num] ++;
        if(count[num] >= 2)
            return true;
    }
    return false;
}

int main()
{
    vector<int> nums;
    //输入处理
    while(true){
        cout << "请输入一串整数，用空格分隔，回车结束\n" 
         << "如果任意值在数组中出现至少两次，返回true，否则返回false" << endl;
        string line;
        getline(cin,line);//读取一行输入
        if (line.empty()) { 
            cout << "请至少输入一个整数" << endl;
            continue;
        }

        //创建字符串流解析输入
        istringstream iss(line);
        int num;
       
        //逐个解析输入
        while (iss >> num) {
            nums.push_back(num);
        }

        // 检查是否读取时发生了错误
        if (iss.fail() && !iss.eof()) { //eof表示没有读取到末尾--没有成功读取完
            cout << "输入错误，请重新输入" << endl;
            iss.ignore(1024,'\n');
            iss.clear();  // 重置错误状态
            continue;     // 重新输入
        }
        break;
    }
    if(if_appear_repeatedly(nums))
        cout << "true" <<endl;
    else 
        cout << "false" <<endl;
    
}