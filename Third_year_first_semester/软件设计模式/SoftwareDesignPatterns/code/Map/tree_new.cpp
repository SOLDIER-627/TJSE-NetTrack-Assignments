/* ----- 使用享元模式重构树的相关功能 ----- */
#include "tree_new.h"
#include <iostream>
#include <unordered_map>

// ========== 享元模式实现 ==========

// 静态成员初始化
std::unordered_map<std::string, TreeIntrinsicState*> TreeFlyweightFactory::flyweightPool;

// TreeIntrinsicState 构造函数
TreeIntrinsicState::TreeIntrinsicState(TreeType treeType, Stage treeStage) 
    : type(treeType), stage(treeStage) {
    // 初始化时设置默认贴图（春季）
    updateSpriteName(Season::Spring);
}

// 根据季节更新贴图名称
void TreeIntrinsicState::updateSpriteName(Season season) {
    if (stage == Stage::Childhood) {
        // 树苗阶段的贴图在所有季节都是相同的
        switch (season) {
        case Season::Spring:
            spriteName = "sapling_spring.png";
            break;
        case Season::Summer:
            spriteName = "sapling_summer.png";
            break;
        case Season::Autumn:
            spriteName = "sapling_autumn.png";
            break;
        case Season::Winter:
            spriteName = "sapling_winter.png";
            break;
        default:
            spriteName = "sapling_spring.png";
            break;
        }
    }
    else {
        // 成熟阶段的贴图根据当前季节变化
        std::string season_suffix;
        switch (season) {
        case Season::Spring:
            season_suffix = "spring";
            break;
        case Season::Summer:
            season_suffix = "summer";
            break;
        case Season::Autumn:
            season_suffix = "autumn";
            break;
        case Season::Winter:
            season_suffix = "winter";
            break;
        default:
            season_suffix = "spring";
            break;
        }

        switch (type) {
        case TreeType::Oak:
            spriteName = "oak_mature_" + season_suffix + ".png";
            break;
        case TreeType::Pine:
            spriteName = "pine_mature_" + season_suffix + ".png";
            break;
        case TreeType::Maple:
            spriteName = "maple_mature_" + season_suffix + ".png";
            break;
        default:
            spriteName = "oak_mature_" + season_suffix + ".png";
            break;
        }
    }
}

// 获取享元对象
TreeIntrinsicState* TreeFlyweightFactory::getFlyweight(TreeType type, Stage stage) {
    // 创建唯一键
    std::string key = std::to_string(static_cast<int>(type)) + "_" + std::to_string(static_cast<int>(stage));
    
    // 检查是否已存在
    auto it = flyweightPool.find(key);
    if (it != flyweightPool.end()) {
        return it->second;  // 返回已存在的享元
    }
    
    // 创建新的享元对象
    TreeIntrinsicState* flyweight = new TreeIntrinsicState(type, stage);
    flyweightPool[key] = flyweight;
    
    return flyweight;
}

// 清理享元池
void TreeFlyweightFactory::clearFlyweightPool() {
    for (auto& pair : flyweightPool) {
        delete pair.second;
    }
    flyweightPool.clear();
}

// ========== TreeNew 类实现 ==========

// 构造函数
TreeNew::TreeNew(TMXTiledMap* tileMap, Layer* objectLayer, Vec2 tile, TreeType ty, Stage st) 
    : extrinsicState(tile) {
    
    // 使用享元工厂获取内在状态
    intrinsicState = TreeFlyweightFactory::getFlyweight(ty, st);
    
    // 初始化外在状态
    extrinsicState.tilePosition = tile;
    extrinsicState.stage = st;
    extrinsicState.growthDays = 0;
    extrinsicState.health = (st == Stage::Childhood) ? 10 : 100;
    
    // 设置基本属性
    this->tilePosition = tile;
    this->stage = st;
    this->growthDays = 0;
    this->health = extrinsicState.health;

    // 创建初始贴图
    update();
    if (!this->getTexture()) {
        CCLOG("Failed to load tree sprite!");
    }

    // 获取树木的像素坐标
    const Size mapSize = tileMap->getMapSize();
    const Size tileSize = tileMap->getTileSize(); 
    Vec2 pixelPosition = getTilePixelPosition(tilePosition, tileSize, mapSize, TileCorner::BOTTOM_CENTER);
    
    // 将精灵的图像上下颠倒
    this->setFlippedY(false);
    // 设置精灵的锚点为底部中心
    this->setAnchorPoint(Vec2(0.44f, -0.01f));
    // 设置精灵的位置
    this->setPosition(pixelPosition);
    // 将精灵添加到物体层
    objectLayer->addChild(this);
}

// 析构函数
TreeNew::~TreeNew() {
    // 享元对象由工厂管理，这里不需要删除
}

// 设置树的透明度
void TreeNew::reduceOpacity() {
    this->setOpacity(150);
}

// 恢复树的透明度
void TreeNew::restoreOpacity() {
    this->setOpacity(255);
}

// 播放被砍的动画 同时生成掉落物
void TreeNew::deathAnimation() {
    Sequence* chopAction;
    if (stage == Stage::Mature) {
        chopAction = Sequence::create(
            RotateBy::create(1.0f, 90),
            FadeOut::create(1.0f),
            nullptr
        );
    }
    else {
        chopAction = Sequence::create(
            FadeOut::create(1.0f),
            nullptr
        );
    }
    this->runAction(chopAction);
}

// 生成掉落物
void TreeNew::generateDrops() {
    auto map = MapManager::getInstance()->getCurrentMap();
    if (!map) {
        CCLOG("Map not found in the scene!--TreeNew::generateDrops");
        return;
    }
    
    auto dropLayer = dynamic_cast<Layer*>(map->getChildByName("DropLayer"));
    if (!dropLayer) {
        CCLOG("ObjectLayer not found in the map!--TreeNew::generateDrops");
        return;
    }
    
    auto treeDrop = new TreeDrop(tilePosition, dropLayer, map);
    treeDrop->generate();
}

// 更新树的贴图
void TreeNew::update() {
    // 获取当前季节
    Season current_season = GameTime::getInstance()->getSeason();
    
    // 更新外在状态
    extrinsicState.growthDays++;
    growthDays = extrinsicState.growthDays;
    
    // 检查生长阶段变化
    if (stage == Stage::Childhood && growthDays >= TREE_GROWTH_THRESHOLD) {
        stage = Stage::Mature;
        extrinsicState.stage = stage;
        
        // 阶段变化需要重新获取享元对象
        TreeIntrinsicState* newIntrinsicState = TreeFlyweightFactory::getFlyweight(
            intrinsicState->getTreeType(), stage);
        intrinsicState = newIntrinsicState;
    }
    
    // 更新享元对象的贴图名称
    intrinsicState->updateSpriteName(current_season);
    
    // 设置贴图
    this->setSpriteFrame(intrinsicState->getSpriteName());
}

// 在瓦片地图上随机生成 num 个树
void TreeNew::randomGenerate(TMXTiledMap* tileMap, Layer* objectLayer, int num, Stage stage) {
    auto floorLayer = tileMap->getLayer("floor");
    if (!floorLayer) {
        CCLOG("Error: 'floor' layer not found in tile map!");
        return;
    }

    const Size mapSize = tileMap->getMapSize();
    const Size tileSize = tileMap->getTileSize();

    std::random_device rd;
    std::mt19937 gen(rd());
    std::uniform_int_distribution<> treeTypeDist(0, 2);
    int maxRetries = 100;

    for (int i = 0; i < num;) {
        int tileX = rand() % static_cast<int>(mapSize.width);
        int tileY = rand() % static_cast<int>(mapSize.height);

        if (floorLayer->getTileGIDAt(Vec2(tileX, tileY)) == 0) {
            continue;
        }

        bool isValidTile = true;
        auto existingSprites = objectLayer->getChildren();
        
        for (auto sprite : existingSprites) {
            auto myObject = dynamic_cast<MyObject*>(sprite);
            if (myObject && myObject->getTilePosition() == Vec2(tileX, tileY)) {
                isValidTile = false;
                break;
            }
        }

        if (isValidTile) {
            TreeType treeType = static_cast<TreeType>(treeTypeDist(gen));
            auto sapling = new TreeNew(tileMap, objectLayer, Vec2(tileX, tileY), treeType, stage);
            i++;
        }

        if (--maxRetries <= 0) {
            CCLOG("Max retries reached, exiting tree generation.");
            break;
        }
    }
}

// 静态方法：遍历objectLayer的所有子节点并调用update
void TreeNew::updateAll(Layer* objectLayer) {
    if (!objectLayer) {
        CCLOG("objectLayer is null!");
        return;
    }
    
    for (auto child : objectLayer->getChildren()) {
        TreeNew* tree = dynamic_cast<TreeNew*>(child);
        if (tree) {
            tree->update();
        }
    }
}