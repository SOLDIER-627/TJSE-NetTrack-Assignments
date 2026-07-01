#pragma once
#include "cocos2d.h"
#include "Map/drop.h"
#include <map>
#include <string>
#include "person/tool.h"

USING_NS_CC;

/*这一部分是宏定义，为避免宏定义冲突，后期应该还要合并到一个统一的头文件*/

const int AXE = 100;//斧头，砍树用
const int HAMMER = 101;//榔头，凿石头
const int DRAFT = 102; //锄头，锄地用
const int KETTLE = 103;//水壶，浇花
const int FISHING_POLE = 104;//钓鱼竿


struct item
{
    std::string name;
    int num;
    int value; //tools的value为0

    item(std::string itemName, const int itemNum = 1)
        :name(itemName), value(0), num(itemNum) {}
    item() : name("nothing"), num(0), value(0) {} // 默认构造函数
};


class Bag {
public:
    Bag();
    void addItem(const item& MyItem);
    int removeItem(const item& MyItem);
    std::vector<item> getItems() const;

private:
    std::vector<item> _items;
};

class BagUI {
public:
    BagUI(Bag* bag);
    ~BagUI();
    void changeBag(); // 切换背包显示状态

private:
    void show();
    void hide();
    //void initKeyboardListener();
    void displayItems();

    Bag* _bag;
    bool _isOpen;
    std::vector<cocos2d::Sprite*> _itemSprites;
    std::vector<cocos2d::Label*> _itemLabels;
};
