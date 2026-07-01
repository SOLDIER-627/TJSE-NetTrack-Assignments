#pragma once
#include "cocos2d.h"
#include "Map/drop.h"
#include <map>
#include <string>
#include "person/tool.h"
#include "bag.h"

USING_NS_CC;

/*这一部分是宏定义，为避免宏定义冲突，后期应该还要合并到一个统一的头文件*/
const int MAN = 1;
const int WOMAN = 0;

const int MIN_OF_ENERGY = 0;
const int INIT_MONEY = 100;
const int INIT_PX = 0;
const int INIT_PY = 0;

/* 移动相关组件（仍然保留） */

class AnimationComponent {
public:
    AnimationComponent() = default;

    // 等价于原 createAnimate()
    void init();

    // 播放行走动画
    void play(Sprite* sprite, const Vec2& delta);

    // 停止并恢复站立帧
    void stop(Sprite* sprite, const Vec2& delta);

private:
    // 等价于原 createAnimations()
    Animation* createAnimations(const std::string& direction);

private:
    Animation* _frontWalkAnimation{ nullptr };
    Animation* _backWalkAnimation{ nullptr };
    Animation* _leftWalkAnimation{ nullptr };
    Animation* _rightWalkAnimation{ nullptr };

    Animate* _frontWalkAnimate{ nullptr };
    Animate* _backWalkAnimate{ nullptr };
    Animate* _leftWalkAnimate{ nullptr };
    Animate* _rightWalkAnimate{ nullptr };
};

class CollisionComponent {
public:
    bool canMove(Sprite* sprite,
                 const Vec2& delta,
                 TMXTiledMap* map);
};

class CameraComponent {
public:
    void moveMap(TMXTiledMap* map, const Vec2& delta);
};

/* ===============================
   Person
   =============================== */

class Person {
protected:
    /* ===== 基础属性 ===== */
    std::string _name;
    std::string _farmName;
    int _sex{ 0 };
    int _level{ 0 };
    int _energy{ 0 };
    int _HP{ 0 };
    int _money{ 0 };
    int _experienceAll{ 0 };

    /* ===== 精灵 ===== */
    Sprite* _sprite{ nullptr };

    /* ===== 工具 ===== */
    Tool* _currentTool{ nullptr };

    /* ===== 背包 ===== */
    Bag   MyBag;
    BagUI MyBagUI;

    /* ===== 组合组件 ===== */
    AnimationComponent _animation;
    CollisionComponent _collision;
    CameraComponent    _camera;

public:
    friend Tool;
    friend Bag;

    /* ===== 构造 ===== */
    Person() : MyBagUI(&MyBag) {}

    /* ===== 初始化 ===== */
    virtual bool init();

    void person_construction(
        const std::string& name,
        int sex,
        const std::string& farmName,
        Scene* currentScene,
        int level = 0,
        int HP = 0,
        int energy = 0,
        int money = 0
    );

    /* ===== Getter / Setter ===== */
    const std::string& getName() const { return _name; }
    void setName(const std::string& name) { _name = name; }

    int getLevel() const { return _level; }
    int getHP() const { return _HP; }
    int getEnergy() const { return _energy; }

    Sprite* getSprite() const { return _sprite; }

    void setTool(Tool* tool) { _currentTool = tool; }
    Tool* getTool() const { return _currentTool; }

    int toolLevel() const { return _level > 50 ? 2 : 1; }

    /* ===== 战斗 / 状态 ===== */
    void decreaseHP(int attack);
    bool isDead() const { return _HP <= 0; }
    void dead();

    void levelUP();
    void moneyUP(int deltaMoney);

    /* ===== Move ====== */

    void move(const Vec2& delta);
    void stop(const Vec2& delta);

    /* ===== 交互 ===== */
    void collectItems();
    void treeBlock(const Vec2& tilePos);
    void updateTreeBlock(const Vec2& tilePos);

    /* ===== 行为 ===== */
    void useTools();
    void startFishing();
    void endFishing();

    /* ===== 坐标 ===== */
    Vec2 getWorldPosition() const;
    Vec2 getTiledPosition() const;

private:
    TMXTiledMap* findCurrentMap();
};
