// 庄稼类
#pragma once
#include "object.h"
#include "drop.h"
#include "../Map/plough.h"
#include "../global.h"

// 前向声明
class Crops;

// ========== 装饰器模式：作物初始化装饰器 ==========
// 抽象装饰器基类
class CropInitializer {
public:
    virtual ~CropInitializer() {}
    virtual void initialize(Crops* crop, TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) = 0;
};

// 基础初始化装饰器（处理通用初始化逻辑）
class BaseCropInitializer : public CropInitializer {
public:
    void initialize(Crops* crop, TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) override;
};

// 装饰器基类
class CropDecorator : public CropInitializer {
protected:
    CropInitializer* next;  // 下一个装饰器
public:
    CropDecorator(CropInitializer* next) : next(next) {}
    virtual ~CropDecorator() { delete next; }
    void initialize(Crops* crop, TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) override {
        if (next) {
            next->initialize(crop, tileMap, cropsLayer, tile, st);
        }
        decorate(crop, tileMap, cropsLayer, tile, st);
    }
    virtual void decorate(Crops* crop, TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) = 0;
};

// 类型装饰器：设置作物类型和图片路径
class TypeDecorator : public CropDecorator {
private:
    CropsType cropType;
    std::string images[3];
public:
    TypeDecorator(CropInitializer* next, CropsType type, const std::string& img1, 
                  const std::string& img2, const std::string& img3)
        : CropDecorator(next), cropType(type) {
        images[0] = img1;
        images[1] = img2;
        images[2] = img3;
    }
    void decorate(Crops* crop, TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) override;
};

// 季节装饰器：设置作物季节
class SeasonDecorator : public CropDecorator {
private:
    Season season;
public:
    SeasonDecorator(CropInitializer* next, Season s) : CropDecorator(next), season(s) {}
    void decorate(Crops* crop, TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) override;
};

// 生长阶段装饰器：设置生长阶段阈值和初始贴图
class StageDecorator : public CropDecorator {
private:
    std::vector<int> thresholds;
public:
    StageDecorator(CropInitializer* next, const std::vector<int>& thresh) 
        : CropDecorator(next), thresholds(thresh) {}
    void decorate(Crops* crop, TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) override;
};

// ========== 作物类 ==========
class Crops : public GrowObject {
protected:
    // 作物的生长季节
    Season cropsSeason;
    // 作物类型
    CropsType type;
    // 存储每个阶段的图片路径
    std::string stageImages[3];  
    // 生长阶段阈值
    std::vector<int> growthStageThreshold;
    // 构造函数
    Crops(){}
    // 静态成员变量，用于记录需要移除的对象
    static std::vector<Node*> nodesToRemove;
    
    // 使用装饰器进行初始化的辅助方法
    friend class CropInitializer;
    friend class BaseCropInitializer;
    friend class CropDecorator;  
public:
    // 更新生长天数
    void grow(); 
        
    // 死亡动画
    void deathAnimation() override;

    // 产生掉落物
    void generateDrops() override;

    // 生长
    void update() override;

    // 收获
    void harvest();

    // 扣血
    virtual void reduceHealth(int damage);

    // 静态方法：遍历cropsLayer的所有子节点并调用update
    static void updateAll(Layer* cropsLayer);
};

// 酸菜类
class Withered : public Crops {
public:
    Withered(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st = Stage::Childhood);
    void update() override {};
};

// 胡萝卜类
class Carrot : public Crops {
public:
    Carrot(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st = Stage::Childhood);
};

// 大蒜类
class Garlic : public Crops {
public:
    Garlic(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st = Stage::Childhood);
};

// 土豆类
class Potato : public Crops {
public:
    Potato(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st = Stage::Childhood);
};

// 玉米类
class Corn : public Crops {
public:
    Corn(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st = Stage::Childhood);
};

// 甜瓜类
class Melon : public Crops {
public:
    Melon(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st = Stage::Childhood);
};

// 西红柿类
class Tomato : public Crops {
public:
    Tomato(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st = Stage::Childhood);
};

// 小白菜类
class Cabbage : public Crops {
public:
    Cabbage(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st = Stage::Childhood);
};

// 茄子类
class Eggplant : public Crops {
public:
    Eggplant(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st = Stage::Childhood);
};

// 南瓜类
class Pumpkin : public Crops {
public:
    Pumpkin(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st = Stage::Childhood);
};