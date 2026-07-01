//g++编译
// 这里我自定义判断了输入的类型
// 循环输入，输入exit退出
#include <iostream>
#include <sstream>
#include <cstring>

using namespace std;

template<typename T>
T max(T t1, T t2, T t3){
    return (t1 >= t2 ? t1 : t2) >= t3 ? (t1 >= t2 ? t1 : t2) : t3;
}

struct Rectangle
{
public:
    int x;
    int y;
    Rectangle(int xx = 0,int yy = 0):x(xx),y(yy){}
    //计算面积
    int area() const{
        return x*y;
    }
    // 重载大于等于号
    bool operator>=(const Rectangle& T) const{
        return this->area() >= T.area();
    }
    // 重载<< (<<是std::ostream类的成员函数)
    friend ostream& operator<<(ostream &os,const Rectangle&rec);
};

ostream& operator<<(ostream &os, const Rectangle& rec){
    os << rec.x << "," << rec.y;
    return os; //返回os是为了支持链式操作
}

// 重载stirng的>=运算符
bool operator>=(const string& str1, const string& str2) {
    return str1.length() >= str2.length();
}


// 模板特化指针类型
template<>
Rectangle* max<Rectangle*>(Rectangle* t1,Rectangle* t2,Rectangle* t3){
    if (t1->area() >= t2->area() && t1->area() >= t3->area())
        return t1;
    else if (t2->area() >= t1->area() && t2->area() >= t3->area())
        return t2;
    else
        return t3;
}

bool isInt(const string &str) {
    istringstream iss(str); // 创建字符串流
    int temp;
    if (!(iss >> temp))// 尝试将字符串解析为int
        return false;// 解析失败
    if (!iss.eof())// 检查流是否已经到达末尾
        return false;       
    return true;            
}

bool isDouble(const string &str) {
    istringstream iss(str); // 创建字符串流
    double temp;
    if (!(iss >> temp))// 尝试将字符串解析为double
        return false;// 解析失败
    if (!iss.eof())// 检查流是否已经到达末尾
        return false;       
    return true;            
}

// 判断是否是单字符
bool isChar(const string &str) {
    return str.size() == 1;
}

// 判断是否是Rectangle
bool isRectangle(const string &str) {
    int flag = 0;
    for(size_t i = 0;i < str.size(); i++){
        if(str[i] == ',')
            flag++;
        if(str[i] != ',' && !isdigit(str[i]))
            return false;
    }
    if(flag == 1)
        return true;
    else 
        return false;
}

Rectangle transform(const string& str)
{   
    size_t i = 0;
    for(;i < str.size(); i++){
        if(str[i] == ',')
            break;
    }
    // 0是起始位置，n是截取长度
    string num1 = str.substr(0,i);
    string num2 = str.substr(i+1,str.size()-i-1);
    Rectangle temp(stoi(num1),stoi(num2));
    return temp;
}

int main()
{
    while(1){
        cout << "请输入三个同类型的数据比较大小（int， double， char， string， Rectangle， Rectangle*）" << endl;
        cout << "输入exit退出" << endl;
        string line;
        getline(cin,line);
        istringstream iss(line);
        string str1,str2,str3;
        iss >> str1;
        if(str1 == "exit")
            break;
        iss >> str2 >> str3;
        if(isInt(str1) && isInt(str1) && isInt(str3)){// int
            // 把string转换成int
            int int1 = stoi(str1),int2 = stoi(str2),int3 = stoi(str3);
            cout << max<int>(int1,int2,int3) << endl;
        }
        else if(isDouble(str1) && isDouble(str1) && isDouble(str3)){// double
            // 把string转换成double
            double double1 = stod(str1),double2 = stod(str2),double3 = stod(str3);
            cout << max<double>(double1,double2,double3) << endl;
        }
        else if(isChar(str1) && isChar(str2) && isChar(str3)){// char
            cout << max<char>(str1[0],str2[0],str3[0]) << endl;
        }
        else if(isRectangle(str1) && isRectangle(str2) && isRectangle(str3)){// Rectangle
            // 第一种方式
            Rectangle rec1 = transform(str1);
            Rectangle rec2 = transform(str2);
            Rectangle rec3 = transform(str3);
            cout << max<Rectangle>(rec1,rec2,rec3) << "（Rectangle）" <<endl;
            // 第二种方式 指针
            Rectangle* p1 = &rec1;
            Rectangle* p2 = &rec2;
            Rectangle* p3 = &rec3;
            cout << *max<Rectangle*>(p1,p2,p3) << "（Rectangle*）" <<endl;
        }
        else {// string
            cout << max<string>(str1,str2,str3) << endl;
        }
    }
    return 0;
}