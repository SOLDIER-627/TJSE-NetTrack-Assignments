#include <iostream>
#include <string>
using namespace std;

class User_Prof
{
private:
    int user_id;
    string name;
    int login_times;
    int played_matches;
    int won_matches;
    float won_ratio;
    string rank;
    static int guest_counter;
public:
    // 构造函数 默认"guest" "beginner"
    User_Prof(string n = "guest", string r = "beginner", int id = 0) :
    name(n), login_times(0), played_matches(0), won_matches(0), won_ratio(0), rank(r) {
        if(name == "guest"){
            guest_counter++;
            user_id = guest_counter;
            name += to_string(user_id);
        }
        else  
            user_id = id;
    }
    // 登录
    void login(){
        login_times++;
        cout << name << "登录成功" << endl;
    }
    // 更新比赛记录
    void updateMatchRecord(bool if_won) {
        played_matches++;
        if (if_won) 
            won_matches++;
        // 计算胜率
        won_ratio = (played_matches > 0) ? (static_cast<float>(won_matches) / played_matches) : 0;
    }
    // 显示用户信息
    void displayProfile() const {
        cout << "name: " << name << endl
             << "login_times: " << login_times << endl
             << "played_matches: " << played_matches << endl
             << "won_matches: " << won_matches << endl
             << "won_ratio: " << won_ratio * 100 << "%" << endl
             << "rank: " << rank << endl;
    }
    // 测试equivalence
    bool operator==(const User_Prof &T) const{
        return this->name == T.name && this->user_id == T.user_id;
    }
};

// 静态成员变量的定义和初始化
int User_Prof::guest_counter = 0;


int main()
{
    // 创建一个默认用户
    User_Prof user1;
    user1.login();
    user1.updateMatchRecord(true);  // 赢了一场比赛
    user1.updateMatchRecord(false); // 输了一场比赛
    user1.displayProfile();
    cout << endl;
    // 创建一个带有名字的用户
    User_Prof user2("Alice", "professional", 1);
    user2.login();
    user2.updateMatchRecord(true); // 赢了一场比赛
    user2.updateMatchRecord(true); // 又赢了一场比赛
    user2.displayProfile();
    cout << endl;
    // 创建另一个默认用户
    User_Prof user3;
    user3.login();
    user3.displayProfile();
    
    return 0;
}