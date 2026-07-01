/* ----- 使用工厂方法模式重构掉落物的相关功能 ----- */
#pragma once
#include "cocos2d.h"
#include <vector>
#include <string>
#include <random>
#include <unordered_map>
#include "../definition.h"
#include "map.h"
USING_NS_CC;

// ========== 工厂方法模式重构：Drop类及其子类 ==========

// 掉落物组类型结构
struct DropItem {
    std::string type;        // 掉落物的类型
    int id;                  // 唯一标识符
    std::string texturePath; // 掉落物的贴图路径
    Vec2 position;           // 掉落物的当前坐标
};

// 掉落物类型结构
class Dropper : public Sprite {
public:
    std::string type;
    Vec2 tilePosition;
    Dropper(Vec2 tile) :tilePosition(tile) {}
    // 获取掉落物的瓦片坐标
    Vec2 getTilePosition() { return tilePosition; }
};

// 抽象产品类：Drop基类
class Drop {
protected:
    Vec2 dropPosition;                       // 掉落物的初始坐标
    std::vector<DropItem> dropItems;         // 掉落物的类型和贴图列表
    float spreadRadius = 5.0f;               // 掉落物散开半径
    Layer* targetLayer;                      // 目标层
    int nextDropId = 0;                      // 用于生成唯一 ID
    TMXTiledMap* tileMap;                    // 地图指针
    // 随机数生成器
    static std::mt19937 gen;

    // 随机生成掉落物数量
    int generateRandomCount(int min, int max);

public:
    // 构造函数
    Drop(const Vec2& position, Layer* targetLayer, TMXTiledMap* tileMap);

    // 添加掉落物
    void addDropItem(const std::string& itemType, const std::string& texturePath);

    // 生成掉落物
    void generate();

    // 删除掉落物（根据 ID）
    void removeDropItemById(int id);

    // 返回掉落物的类型
    std::string getType();
    
    // 虚析构函数
    virtual ~Drop() {}
};

// 具体产品类：树掉落物
class TreeDrop : public Drop {
public:
    // 构造函数
    TreeDrop(const Vec2& position, Layer* targetLayer, TMXTiledMap* tileMap);
};

// 具体产品类：石头掉落物
class StoneDrop : public Drop {
private:
    // 石头类型到掉落物类型和贴图路径的映射表
    static const std::unordered_map<StoneType, std::pair<std::string, std::string>> stoneDropMap;

public:
    // 构造函数
    StoneDrop(const Vec2& position, Layer* targetLayer, StoneType type, TMXTiledMap* tileMap);
};

// 具体产品类：农作物掉落物
class CropsDrop : public Drop {
private:
    // 农作物类型到掉落物类型和贴图路径的映射表
    static const std::unordered_map<CropsType, std::pair<std::string, std::string>> cropsDropMap;
public:
    // 构造函数
    CropsDrop(const Vec2& position, Layer* targetLayer, CropsType type, TMXTiledMap* tileMap);
};

// ========== 工厂方法模式实现 ==========

// 抽象工厂类
class DropFactory {
public:
    virtual ~DropFactory() {}
    // 工厂方法：创建Drop对象
    virtual Drop* createDrop(const Vec2& position, Layer* targetLayer, TMXTiledMap* tileMap) = 0;
};

// 具体工厂类：树掉落物工厂
class TreeDropFactory : public DropFactory {
public:
    // 实现工厂方法
    Drop* createDrop(const Vec2& position, Layer* targetLayer, TMXTiledMap* tileMap) override {
        return new TreeDrop(position, targetLayer, tileMap);
    }
};

// 具体工厂类：石头掉落物工厂
class StoneDropFactory : public DropFactory {
private:
    StoneType stoneType;  // 石头类型参数
public:
    // 构造函数，指定石头类型
    StoneDropFactory(StoneType type) : stoneType(type) {}
    
    // 实现工厂方法
    Drop* createDrop(const Vec2& position, Layer* targetLayer, TMXTiledMap* tileMap) override {
        return new StoneDrop(position, targetLayer, stoneType, tileMap);
    }
};

// 具体工厂类：农作物掉落物工厂
class CropsDropFactory : public DropFactory {
private:
    CropsType cropsType;  // 农作物类型参数
    
public:
    // 构造函数，指定农作物类型
    CropsDropFactory(CropsType type) : cropsType(type) {}
    
    // 实现工厂方法
    Drop* createDrop(const Vec2& position, Layer* targetLayer, TMXTiledMap* tileMap) override {
        return new CropsDrop(position, targetLayer, cropsType, tileMap);
    }
};

// 掉落物管理器类（简化客户端使用）
class DropManager {
private:
    // 工厂映射表
    static std::unordered_map<std::string, DropFactory*> factoryMap;
    
public:
    // 初始化工厂映射表
    static void initializeFactories();
    
    // 创建掉落物（简化接口）
    static Drop* createDrop(const std::string& dropType, const Vec2& position, 
                           Layer* targetLayer, TMXTiledMap* tileMap, 
                           StoneType stoneType = StoneType::Stone,
                           CropsType cropsType = CropsType::Carrot);
    
    // 清理工厂资源
    static void cleanup();
};