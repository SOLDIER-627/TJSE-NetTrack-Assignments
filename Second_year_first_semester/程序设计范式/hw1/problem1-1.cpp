#include <iostream>
#include <fstream>
#include <string>

using namespace std;

// 将字符串转换为小写
string UpperToLower(const string& word) {
    string lower_word = word;
    //范围-based for 循环 遍历容器每一个字符 char& ch：表示对 lower_word 中的每一个字符的引用
    for (char& ch : lower_word) {  
        ch = tolower(ch);  
    }
    return lower_word;
}

int main() {
    int count = 0;  //计数器
    string word;

    //打开文件
    ifstream file("example.txt");
    if (!file) {
        cerr << "无法打开文件。" << endl;
        return 1;
    }

    //逐个读取单词
    while (file >> word) {
        if (UpperToLower(word) == "that") {
            count++;
        }
    }

    file.close();

    cout << "单词 'that' 在文件中出现了 " << count << " 次" << endl;

    return 0;
}