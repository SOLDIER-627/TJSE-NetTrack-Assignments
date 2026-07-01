#include "cocos2d.h"
#include <vector>
#include <string>
#include "person.h"
#include <iostream>
#include "definition.h"
#include "global.h"
#include "totaltools.h"
#include "bagcell.h"


const float BAG_LEFT_LOCATION = 500.0;
const float BAG_UP_LOCATION = 675.0;
const float BAG_RIGHT_LOCATION = 1600;
const float BAG_CELL_X = 95.0;
const float BAG_CELL_Y = 105.0;

Bag::Bag() : _items(36, item()) {
    _items[0] = item("axe");
    _items[1] = item("hammer");
    _items[2] = item("draft");
    _items[3] = item("kettle");
    _items[4] = item("fishing_pole");
    _items[5] = item(SEED_CARROT, 20);
    _items[6] = item(SEED_CORN, 20);
    _items[7] = item(SEED_CABBAGE, 20);
}

void Bag::addItem(const item& MyItem) {
    for (auto& it : _items) {
        if (it.name == MyItem.name) {
            it.num += MyItem.num;
            return;
        }
    }
    // 找到第一个"nothing"位置添加
    for (auto& it : _items) {
        if (it.name == "nothing") {
            it = MyItem;
            return;
        }
    }
}

int Bag::removeItem(const item& MyItem) {
    for (auto& it : _items) {
        if (it.name == MyItem.name) {
            it.num -= MyItem.num;
            if (it.num <= 0) {
                it = item(); // 重置为nothing
            }
            return it.num;
        }
    }
    return -1; // 物品不存在
}

std::vector<item> Bag::getItems() const {
    return _items;
}




BagUI::BagUI(Bag* bag) : _bag(bag), _isOpen(false) {

}

BagUI::~BagUI() {
    hide();
}


void BagUI::changeBag() {
    _isOpen ? hide() : show();
}

void BagUI::show() {
    _isOpen = true;

    // 显示背包背景
    auto bg = cocos2d::Sprite::create("bag/BagBackground.png");
    bg->setPosition(1024, 576);
    bg->setScale(1.5f);
    bg->setName("bagBackground");
    cocos2d::Director::getInstance()->getRunningScene()->addChild(bg, BAGLAYER);

    displayItems();
}

void BagUI::hide() {
    _isOpen = false;

    // 移除所有UI元素
    auto bg = cocos2d::Director::getInstance()->getRunningScene()->getChildByName("bagBackground");
    if (bg) bg->removeFromParent();

    for (auto sprite : _itemSprites) sprite->removeFromParent();
    for (auto label : _itemLabels) label->removeFromParent();

    _itemSprites.clear();
    _itemLabels.clear();
}

void BagUI::displayItems() {
    float x = BAG_LEFT_LOCATION;
    float y = BAG_UP_LOCATION;
    int index = 0;

    for (const auto& item : _bag->getItems()) {
        if (item.name == "nothing") continue; // 跳过空位

        // 创建物品精灵
        cocos2d::Sprite* sprite;
        if (isFiveTool(item.name)) {
            sprite = cocos2d::Sprite::create("tool/" + item.name + std::to_string(leading_charactor.toolLevel()) + ".png");
            sprite->setScale(3.0f);
        }
        else if (item.name.find("drop") != std::string::npos) {
            sprite = cocos2d::Sprite::create("bag/" + item.name + ".png");
            sprite->setScale(4.0f);
        }
        else {
            sprite = cocos2d::Sprite::create("bag/" + item.name + ".png");
        }
        sprite->setPosition(cocos2d::Vec2(x, y));
        cocos2d::Director::getInstance()->getRunningScene()->addChild(sprite, BAGLAYER);
        _itemSprites.push_back(sprite);

        // 创建物品数量标签
        auto label = cocos2d::Label::createWithSystemFont(std::to_string(item.num), "Arial", 20);
        label->setPosition(x + 25, y - 25);
        cocos2d::Director::getInstance()->getRunningScene()->addChild(label, BAGLAYER);
        _itemLabels.push_back(label);

        // 更新位置
        x += BAG_CELL_X;
        if (x > BAG_RIGHT_LOCATION) {
            x = BAG_LEFT_LOCATION;
            y -= BAG_CELL_Y;
        }
    }
}
