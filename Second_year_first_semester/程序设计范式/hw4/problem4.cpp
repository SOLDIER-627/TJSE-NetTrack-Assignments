//g++编译
#include <iostream>
#include <ctime>
using namespace std;

class test
{   
public:
    int num;
    test(int n = 0):num(n){}
    virtual void virtualFunction(){
        for(int i = 0; i < 114514; i++)
            num = i;
    }
    void nonVirtualFunction(){
        for(int i = 0; i < 114514; i++)
            num = i;
    }
};


class son:public test
{
public: 
    // 重写虚函数 
    void virtualFunction() override{
        for(int i = 0; i < 114514; i++)
            num = i;
    }
};

int main()
{
    // 上转型：指将一个派生类的对象转换为它的基类类型
    // 虚函数的调用会根据实际对象的类型来确定（动态绑定）
    // 非虚函数则根据指针的类型来决定（静态绑定）
    son s; // 创建子类
    test* ptr = &s; // 上转型

    // CLOCKS_PER_SEC（每秒的时钟刻度数）

    // 测试直接调用
    clock_t start = clock();
    for (int i = 0; i < 62791; i++) {
        s.virtualFunction();  // 虚函数调用
    }
    clock_t end = clock();
    cout << "直接调用虚函数用时 " << double(end - start) / CLOCKS_PER_SEC << "秒" << endl;

    // 测试非虚函数调用
    start = clock();
    for (int i = 0; i < 62791; i++) {
        s.nonVirtualFunction();  // 虚函数调用
    }
    end = clock();
    cout << "直接调用非虚函数用时 " << double(end - start) / CLOCKS_PER_SEC << "秒" << endl;

    // 测试虚函数调用
    start = clock();
    for (int i = 0; i < 62791; i++) {
        ptr->virtualFunction();  // 虚函数调用
    }
    end = clock();
    cout << "指针调用虚函数用时 " << double(end - start) / CLOCKS_PER_SEC << "秒" << endl;

    // 测试非虚函数调用
    start = clock();
    for (int i = 0; i < 62791; i++) {
        ptr->nonVirtualFunction();  // 虚函数调用
    }
    end = clock();
    cout << "指针调用非虚函数用时 " << double(end - start) / CLOCKS_PER_SEC << "秒" << endl;

    // 虚函数的性能开销比非虚函数略高，尤其在需要频繁调用时，因为涉及到动态绑定和间接跳转
    return 0;
}