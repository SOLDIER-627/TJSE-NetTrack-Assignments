//g++编译
#include <iostream>
using namespace std;

class Traveler
{
private:
    string name;
public:
    // 构造函数
    Traveler(const string& n):name(n){}
    // copy构造 注意引用的使用
    // const表示传入的参数T是一个常量引用
    Traveler(const Traveler& T):name(T.name){}
    // 赋值运算
    Traveler& operator=(const Traveler& T){
        this->name = T.name;
        return *this;
    }
    // 打印 Traveler 对象的信息
    void print() const {
        cout << "Traveler name: " << name << endl;
    }
};

class Pager
{
private:
    string number;
public:
    // 构造函数
    Pager(const string& n):number(n){}
    // copy构造 注意引用的使用
    // const表示传入的参数T是一个常量引用
    Pager(const Pager& T):Pager(T.number){}
    // 赋值运算
    Pager& operator=(const Pager& T){
        this->number = T.number;
        return *this;
    }
     // 打印 Pager 对象的信息
    void print() const {
        cout << "Pager number: " << number << endl;
    }
};

class BusinessTraveler:public Traveler
{
private:
    Pager pager;
public:
    // 默认构造 空字符串
    BusinessTraveler():Traveler(""),pager(""){}
    // 传入string构造
    BusinessTraveler(const string& name,const string& number):Traveler(name),pager(number){}
    // 复制构造
    BusinessTraveler(const BusinessTraveler& T):Traveler(T),pager(T.pager){}
    // 赋值构造
    BusinessTraveler& operator=(const BusinessTraveler& T){
        Traveler::operator=(T);
        this->pager = T.pager;
        return *this;
    }
    // 打印BusinessTraveler对象的信息
    void print() const {
        Traveler::print();// 调用基类的print
        pager.print();// 打印Pager
    }
};

int main() {
    // 使用默认构造
    BusinessTraveler p1;
    p1.print();

    // 使用带参数的构造函数
    BusinessTraveler p2("Alice", "114514");
    p2.print();

    // 拷贝构造
    BusinessTraveler p3(p2);
    p3.print();

    // 赋值构造
    BusinessTraveler p4;
    p4 = p2;
    p4.print();  // 输出 bt2 的值

    return 0;
}