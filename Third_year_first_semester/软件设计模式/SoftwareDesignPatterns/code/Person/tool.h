#pragma once

#include "cocos2d.h"
#include "person.h"
#include "../Map/map.h"

USING_NS_CC;

// Strategy Pattern Interface
class ToolStrategy {
public:
    virtual ~ToolStrategy() {}
    virtual void use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) = 0;
};

// Concrete Strategies
class AxeStrategy : public ToolStrategy {
public:
    void use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) override;
};

class HammerStrategy : public ToolStrategy {
public:
    void use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) override;
};

class HoeStrategy : public ToolStrategy {
public:
    void use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) override;
};

class WaterStrategy : public ToolStrategy {
public:
    void use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) override;
};

class SeedStrategy : public ToolStrategy {
private:
    std::string _seedName;
public:
    SeedStrategy(const std::string& seedName) : _seedName(seedName) {}
    void use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) override;
};

class FishingStrategy : public ToolStrategy {
public:
    void use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) override;
};

//5大工具
class Tool : public Node {
protected:
    std::string _name;
    int _level;
    int _attackPower;
    ToolStrategy* _strategy;

public:
    cocos2d::Sprite* _toolsprite;
    Tool();
    Tool(const std::string& name, int level = 1, int attackPower = 0);
    virtual ~Tool();

    bool init(const std::string& name, int level = 1, int attackPower = 0);
    
    // 获取和设置属性
    const std::string& getName() const { return _name; }
    void setName(const std::string& name) { _name = name; }

    int getLevel() const { return _level; } 
    void setLevel(int level) { _level = level; }

    int getAttackPower() const { return _attackPower; }
    void setAttackPower(int attackPower) { _attackPower = attackPower; }

    // 使用工具 - Delegates to strategy
    void use(Person* person, Vec2 targetTilePos, TMXTiledMap* map);

    void setStrategy(ToolStrategy* strategy) {
        if (_strategy) delete _strategy;
        _strategy = strategy;
    }
};
