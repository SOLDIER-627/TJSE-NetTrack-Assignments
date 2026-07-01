#pragma once
#include "cocos2d.h"
#include "object.h"
#include "drop.h"
#include "../Control\Time.h"

USING_NS_CC;

// ========== 享元模式：树的内在状态 ==========

// 树的内在状态类（享元）
class TreeIntrinsicState {
private:
    TreeType type;           // 树的种类
    Stage stage;            // 树的阶段
    std::string spriteName; // 贴图名称
    
public:
    TreeIntrinsicState(TreeType treeType, Stage treeStage);
    
    // 获取内在状态
    TreeType getTreeType() const { return type; }
    Stage getTreeStage() const { return stage; }
    std::string getSpriteName() const { return spriteName; }
    
    // 根据季节更新贴图名称
    void updateSpriteName(Season season);
    
    // 比较操作符，用于享元工厂
    bool operator==(const TreeIntrinsicState& other) const {
        return type == other.type && stage == other.stage;
    }
};

// 享元工厂类
class TreeFlyweightFactory {
private:
    static std::unordered_map<std::string, TreeIntrinsicState*> flyweightPool;
    
public:
    // 获取享元对象
    static TreeIntrinsicState* getFlyweight(TreeType type, Stage stage);
    
    // 清理享元池
    static void clearFlyweightPool();
};

// ========== 享元模式：树的外在状态和具体类 ==========

// 树的外在状态类
class TreeExtrinsicState {
public:
    Vec2 tilePosition;      // 瓦片坐标
    int growthDays;         // 生长天数
    int health;             // 血量
    
    TreeExtrinsicState(Vec2 position) 
        : tilePosition(position), growthDays(0), health(0) {}
};

// 重构后的树类（使用享元模式）
class TreeNew : public GrowObject {
private:
    TreeIntrinsicState* intrinsicState;  // 内在状态（享元）
    TreeExtrinsicState extrinsicState;   // 外在状态
    
public:
    // 构造函数
    TreeNew(TMXTiledMap* tileMap, Layer* objectLayer, Vec2 tile, TreeType ty, Stage st = Stage::Childhood);
    
    // 析构函数
    ~TreeNew();
    
    // 获取内在状态
    TreeIntrinsicState* getIntrinsicState() const { return intrinsicState; }
    
    // 获取外在状态
    TreeExtrinsicState& getExtrinsicState() { return extrinsicState; }
    
    // 在瓦片地图上随机生成 num 个树苗
    static void randomGenerate(TMXTiledMap* tileMap, Layer* objectLayer, int num, Stage stage);
    
    // 静态方法：遍历objectLayer的所有子节点并调用update
    static void updateAll(Layer* objectLayer);
    
    // 更新树的贴图
    void update() override;
    
    // 死亡动画
    void deathAnimation() override;
    
    // 产生掉落物
    void generateDrops() override;
    
    // 设置树的透明度
    void reduceOpacity();
    
    // 恢复树的透明度
    void restoreOpacity();
    
    // 获取树的类型
    TreeType getTreeType() const { return intrinsicState->getTreeType(); }
    
    // 获取树的阶段
    Stage getTreeStage() const { return intrinsicState->getTreeStage(); }
};