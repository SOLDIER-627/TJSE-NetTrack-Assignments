//g++编译
#include <iostream>
using namespace std;

class base
{
public: 
    int value;
    base(int v = 0):value(v){}
    virtual ~base() = default; // 默认析构函数
    virtual base* clone() const{
        base* p = new base(*this);
        return p;
    }
    virtual void print() const{
        cout << "base value：" << value << endl;
    }
};

class son1:public base
{
public:
    son1(int v = 0):base(v){}
    son1* clone() const override{
        son1* p = new son1(*this);
        return p;
    }
    void print() const override{
        cout << "son1 value：" << value << endl;
    }
};

class son2:public base
{
public:
    son2(int v = 0):base(v){}
    son2* clone() const override{
        son2* p = new son2(*this);
        return p;
    }
    void print() const override{
        cout << "son2 value：" << value << endl;
    }
};

int main()
{
    son1 s1(1);
    son2 s2(2);
    base* ptr_s1 = s1.clone();
    base* ptr_s2 = s2.clone();
    ptr_s1->print();
    ptr_s2->print();

    base b;
    base* ptr_b = b.clone();
    ptr_b->print();
}