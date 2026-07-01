#include <iostream>
#include <limits>
using namespace std;

#define MAX_LEN 1000000000//int 2,147,483,647

class chocolateList//链表
{
public:
    chocolateList* next;//指针
    int number;//编号
    static chocolateList* head;

    chocolateList(int num):number(num){}
};

// 静态成员初始化
chocolateList* chocolateList::head = nullptr;

void creat_node(int input){
    int i = 1;
    chocolateList* temp = chocolateList::head;
    while(i <= input){
        chocolateList* newnode = new chocolateList(i);
        if(chocolateList::head == nullptr){
            chocolateList::head = newnode;
            temp = chocolateList::head;
        }
        else{
            temp -> next = newnode;
            temp = temp -> next;
        }
        i++;
    }
    temp -> next = chocolateList::head;//循环单链表
    
}

bool should_eat(int count){
    if(count % 7 == 0){
        return true;
    }
        
    
        
    for(int i = 1;i < MAX_LEN && count / i - 7 > 0; i *= 10){
        if((count / i - 7) % 10 == 0){
        return true;
    }
    }
    return false;
}

int main()
{
    cout << "请输入巧克力的个数n：";
retry:
    int input;
    cin >> input;
    if(cin.fail() || input < 1){
        cout << "您输入巧克力的个数n错误，请重新输入" << endl;
        cin.clear();
        cin.ignore(numeric_limits<streamsize>::max(), '\n');
        goto retry;
    }
    
    //创建初始链表
    creat_node(input);

    int count = 1;
    chocolateList* temp = chocolateList::head;
    while(temp -> next != temp){
        count ++;//下一个该不该吃
        if(should_eat(count)){
            chocolateList* del = temp -> next;
            temp -> next = temp -> next -> next;
            delete del;//吃
            //吃了下一个就不移动了，继续数
        }
        else
            temp = temp -> next;
    }

    cout << "最后带给款爷的是第 " << temp -> number << " 个巧克力" << endl;

    //释放内存
    delete(temp);
    return 0;
}