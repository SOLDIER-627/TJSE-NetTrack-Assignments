#include <iostream>
#include <string>

using namespace std;

void fun1(string* str)
{
    string add_str = "---2354100";
    *str = *str + add_str;
}

void fun2(string& str)
{
    string add_str = "---HZY";
    str = str + add_str;
}


int main()
{
    string str = "I LOVE TJU";
    cout << str << endl;

    fun1(&str);
    cout << str << endl;

    fun2(str);
    cout << str << endl;
    return 0;
}
