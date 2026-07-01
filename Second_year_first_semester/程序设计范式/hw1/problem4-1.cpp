#include <iostream>
#include <string>

using namespace std;

typedef struct 
{
    int num;
    string name;
    string address;
}Student;


int main()
{
    Student s1;
    s1.num = 2354100;
    s1.name = "Hao Zheyi";
    s1.address = "Shanghai";
    cout << "学号:" << s1.num << endl << "姓名:" << s1.name << endl << "地址:" << s1.address << endl;

    Student* p1 = &s1;

    p1 -> num = 1145140;
    p1 -> name = "Xianbei";
    p1 -> address = "nihongguo";

    cout << "学号:" << p1 -> num << endl << "姓名:" << p1 -> name << endl << "地址:" << p1 -> address << endl;

    return 0;
    
}