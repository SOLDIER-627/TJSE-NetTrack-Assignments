#include <iostream>
#include <vector>

using namespace std;

int main()
{
    vector<float> vec(25);

    cout << "请输入25个浮点数" << endl;
    for(int i=0; i<25; i++){
        cin >> vec[i];
    }

    //遍历打印
    for (int val : vec){
        cout << val << " ";
    }   
    cout << endl;

    //平方
    for(int i=0; i<25; i++){
        vec[i] *= vec[i];
    }

     //遍历打印
    for (float val : vec){
        cout << val << " ";
    }   
    cout << endl;
    return 0;
}