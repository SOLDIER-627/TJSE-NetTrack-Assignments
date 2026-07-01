//注：本作业vscode编写，g++编译运行，结果有出入请谅解
#include <iostream>
#include <vector>
#include <string>
#include <sstream>
#include <cmath>
using namespace std;

#define MAX_NUMS_LENTH 1000000

bool if_right(const vector<int> nums, const unsigned int indexDiff, const unsigned int valueDiff)
{
    for(size_t i = 0; i < nums.size(); i++) {
        for(size_t j = i + 1; j < nums.size(); j++) { //j 从 i+1 开始，避免重复比较
            if (j - i <= indexDiff && abs(nums[i] - nums[j]) <= valueDiff) { //i != j已经满足
                return true;
            }
        }
    }
    return false;
}

int main()
{
    vector<int> nums;
    unsigned indexDiff;
    int valueDiff;
    cout << "该程序用于判定给定整数数组nums和两个整数indexDiff和valueDiff是否存在下标满足：" 
         << endl << "1.i != j" 
         << endl << "2.abs(i - j) <= indexDiff" 
         << endl << "3.abs(nums[i] - nums[j]) <= valueDiff"
         << endl << "如果存在，返回 true ；否则，返回 false" << endl;
    //输入数组
    while(true){
        cout << "请输入一串整数（整数数组 nums），用空格分隔，回车结束" << endl;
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
    //输入indexDiff
    while(true){
        cout << "请输入indexDiff" << endl;
        cin >> indexDiff;
        if(cin.fail() || indexDiff > MAX_NUMS_LENTH || indexDiff < 1){
            cin.clear();
            cin.ignore(1024,'\n');
            cout << "输入错误，请重新输入" << endl;
            continue;
        }
        break;
    }
    //输入valueDiff
    while(true){
        cout << "请输入valueDiff" << endl;
        cin >> valueDiff;
        if(cin.fail() || valueDiff > (int)pow(10,9) || valueDiff < 0){
            cin.clear();
            cin.ignore(1024,'\n');
            cout << "输入错误，请重新输入" << endl;
            continue;
        }
        break;
    }

    if(if_right(nums,indexDiff,valueDiff))
        cout << "true" <<endl;
    else 
        cout << "false" <<endl;
    
}