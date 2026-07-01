//注：本作业vscode编写，g++编译运行，结果有出入请谅解
#include <iostream>
#include <vector>
#include <string>
#include <sstream>
#include <cmath>
using namespace std;

#define MAX_NUMS_LENTH 1000000
#define MAX_K 1000000

bool if_right(const vector<int> nums, const unsigned int k)
{
    for(size_t i = 0; i < nums.size(); i++) {
        for(size_t j = i + 1; j < nums.size(); j++) { //j 从 i+1 开始，避免重复比较
            if (nums[i] == nums[j] && (j - i == k)) { //直接检查索引差 因为j > i
                return true;
            }
        }
    }
    return false;
}

int main()
{
    vector<int> nums;
    unsigned int k;
    //输入数组
    while(true){
        cout << "请输入一串整数，用空格分隔，回车结束" << endl;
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
    //输入整数
    while(true){
        cout << "请输入一个整数k,若数组存在索引i和j，" << endl
             << "使得nums[i] == nums[j]并且abs(i - j) <= k，则返回true，否则返回false"
             <<endl;
        
        cin >> k;
        if(cin.fail() || k > MAX_K || k < 0){
            cin.clear();
            cin.ignore(1024,'\n');
            cout << "输入错误，请重新输入" << endl;
            continue;
        }
        break;
    }

    if(if_right(nums,k))
        cout << "true" <<endl;
    else 
        cout << "false" <<endl;
    
}