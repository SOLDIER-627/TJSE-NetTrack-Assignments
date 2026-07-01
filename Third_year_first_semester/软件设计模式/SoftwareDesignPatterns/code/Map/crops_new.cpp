#include "Crops.h"

// 定义静态成员变量
std::vector<Node*> Crops::nodesToRemove;

// ========== 装饰器模式实现 ==========
// 基础初始化装饰器实现
void BaseCropInitializer::initialize(Crops* crop, TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) {
    // 设置基本属性
    crop->tilePosition = tile;
    crop->stage = st;
    
    // 获取像素坐标
    const Size mapSize = tileMap->getMapSize();
    const Size tileSize = tileMap->getTileSize();
    Vec2 pixelPosition = getTilePixelPosition(tile, tileSize, mapSize, TileCorner::BOTTOM_CENTER);
    
    // 设置精灵的基本属性
    crop->setFlippedY(false);
    crop->setAnchorPoint(Vec2(0.42f, -0.0f));
    crop->setPosition(pixelPosition);
    
    // 将精灵添加到物体层
    cropsLayer->addChild(crop);
}

// 类型装饰器实现
void TypeDecorator::decorate(Crops* crop, TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) {
    // 设置作物类型
    crop->type = cropType;
    // 设置图片路径
    crop->stageImages[0] = images[0];
    crop->stageImages[1] = images[1];
    crop->stageImages[2] = images[2];
}

// 季节装饰器实现
void SeasonDecorator::decorate(Crops* crop, TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) {
    crop->cropsSeason = season;
}

// 生长阶段装饰器实现
void StageDecorator::decorate(Crops* crop, TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) {
    // 设置生长阶段阈值
    crop->growthStageThreshold = thresholds;
    
    // 根据阶段设置初始贴图
    if (st == Stage::Childhood) {
        crop->setSpriteFrame(crop->stageImages[0]);
    }
    else if (st == Stage::Growth) {
        crop->setSpriteFrame(crop->stageImages[1]);
    }
    else {
        crop->setSpriteFrame(crop->stageImages[2]);
    }
    
    // 检查贴图是否加载成功
    if (!crop->getTexture()) {
        CCLOG("Failed to load sprite!");
    }
}

// 生长
void Crops::update() {
    // 获取当前季节
    Season current_season = GameTime::getInstance()->getSeason();
    auto map = MapManager::getInstance()->getCurrentMap();
    if(!map) {
        CCLOG("Map not found in the scene!--crops");
        return;
    }
    // 获取 cropsLayer
    auto cropsLayer = dynamic_cast<Layer*>(map->getChildByName("CropsLayer"));
    if (!cropsLayer) {
        CCLOG("cropsLayer not found in the map!--crops");
        return;
    }
    // 如果当前季节与作物季节不匹配
    if (current_season != cropsSeason) {
        nodesToRemove.push_back(this);  // 记录需要移除的对象，等迭代结束再移除，避免迭代器被删除
        return; // 提前返回，避免继续执行生长逻辑
    }
    // 如果季节匹配，且耕地浇水，继续生长 
    // 获取 ploughLayer
    auto ploughLayer = dynamic_cast<Layer*>(map->getChildByName("PloughLayer"));
    if (!ploughLayer) {
        CCLOG("PloughLayer not found in the map!--crops");
        return;
    }
    // 遍历 PloughLayer 的子节点，找到坐标为 tilePosition 的耕地
    bool isWatered = false;
    bool isFertilized = false;
    bool findPlough = false;
    for (auto child : ploughLayer->getChildren()) {
        auto plough = dynamic_cast<Plough*>(child);  // 假设 Plough 是耕地对象的类
        if (plough && plough->getTilePosition() == tilePosition) {
            findPlough = true;
            // 检查耕地状态
            LandState landState = plough->getState();
            if (landState == LandState::Watered || landState == LandState::FertilizedWatered) {
                isWatered = true;
            }
            if (landState == LandState::Fertilized || landState == LandState::FertilizedWatered) {
                isFertilized = true;
            }
            break;
        }
    }
    // 没找到下面的耕地就删除精灵
    if (!findPlough) {
        nodesToRemove.push_back(this);  // 记录需要移除的对象，等迭代结束再移除，避免迭代器被删除
        return;
    }
    // 如果耕地已浇水，作物继续生长
    if (isWatered) {
        CCLOG("isWatered");
        if (isFertilized) {
            // 如果施肥，生长天数增加 2
            growthDays += 2;
            // CCLOG("Crop grows faster due to fertilization! Growth days += 2.");
        }
        else {
            // 如果只浇水，生长天数增加 1
            growthDays++;
            // CCLOG("Crop grows normally. Growth days += 1.");
        }
        // 检查是否需要更新阶段
        if (stage == Stage::Mature)
            return;
        else if (stage == Stage::Childhood) {
            if (growthDays >= growthStageThreshold[1]) {
                stage = Stage::Growth;  // 更新阶段
                this->setSpriteFrame(stageImages[1]);
            }
        }
        else if (stage == Stage::Growth) {
            if (growthDays >= growthStageThreshold[2]) {
                stage = Stage::Mature;  // 更新阶段
                this->setSpriteFrame(stageImages[2]);
            }
        }
    }
}

// 静态方法：遍历cropsLayer的所有子节点并调用update
void Crops::updateAll(Layer* cropsLayer) {
    if (!cropsLayer) {
        CCLOG("cropsLayer is null!");
        return;
    }
    // 遍历 cropsLayer 的所有子节点
    for (auto child : cropsLayer->getChildren()) {
        // 检查子节点是否是 Crop 类的实例
        Crops* crops = dynamic_cast<Crops*>(child);
        if (crops) {
            crops->update();  // 调用 update() 方法
        }
    }
    // 遍历结束后统一移除对象
    for (auto it = nodesToRemove.begin(); it != nodesToRemove.end(); ) {
        Vec2 tilePosition = dynamic_cast<Crops*>(*it)->tilePosition;
        (*it)->removeFromParent();  // 移除节点
        it = nodesToRemove.erase(it);  // 会删除当前元素，并返回一个指向被删除元素之后元素的迭代器
        auto map = MapManager::getInstance()->getCurrentMap();
        if (!map) {
            CCLOG("Map not found in the scene!--crops");
            return;
        }
        // 获取 cropsLayer
        auto cropsLayer = dynamic_cast<Layer*>(map->getChildByName("CropsLayer"));
        if (!cropsLayer) {
            CCLOG("cropsLayer not found in the map!--crops");
            return;
        }
        // 销毁变成酸菜
        auto temp = new Withered(map, cropsLayer, tilePosition, Stage::Childhood);
    }
    // 清空 nodesToRemove
    nodesToRemove.clear();

}

// 收获
void Crops::harvest() {
    if (stage == Stage::Mature) {
        auto deathAnim = CallFunc::create([this]() {
            deathAnimation();  // 播放死亡动画
            });
        auto generateDropsAction = CallFunc::create([this]() {
            generateDrops();   // 产生掉落物
            });
        auto removeAction = CallFunc::create([this]() {
            this->removeFromParent();  // 移除对象
            });
        auto delay = DelayTime::create(1.0f);  // 延迟1秒
        // 按顺序执行动作
        this->runAction(Sequence::create(
            deathAnim,
            delay,
            generateDropsAction,
            removeAction,
            nullptr
        ));
    }
}

// 减少血量
void Crops::reduceHealth(int damage) {
    health -= damage;
    if (health <= 0) {
        this->removeFromParent(); // 移除
    }
}

// 死亡动画
void Crops::deathAnimation() {
    // 播放碎裂动画
    auto chopAction = Sequence::create(
        FadeOut::create(0.5f),
        nullptr
    );
    this->runAction(chopAction);
}

// 生成掉落物
void Crops::generateDrops() {
    // 酸菜直接返回
    if (type == CropsType::Withered)
        return;
    // 获取当前地图
    auto map = MapManager::getInstance()->getCurrentMap();
    if (!map) {
        CCLOG("Map not found in the scene!--crops--generateDrops");
        return;
    }
    // 获取 dropLayer
    auto dropLayer = dynamic_cast<Layer*>(map->getChildByName("DropLayer"));
    if (!dropLayer) {
        // 如果不存在，创建一个新的掉落物层
        dropLayer = Layer::create();
        dropLayer->setName("DropLayer");
        map->addChild(dropLayer);
    }
    // 创建掉落物
    auto cropsDrop = new CropsDrop(tilePosition, dropLayer, type, map);  // 使用树的瓦片坐标作为掉落物的生成位置
    cropsDrop->generate(); // 生成掉落物
}

// 酸菜 - 使用装饰器模式（特殊处理，不需要季节和阶段装饰器）
Withered::Withered(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st){
    // 创建装饰器链：Base -> Type（酸菜不需要季节和阶段装饰器）
    BaseCropInitializer* base = new BaseCropInitializer();
    TypeDecorator* typeDecorator = new TypeDecorator(base, CropsType::Withered, 
                                                      "withered.png", "withered.png", "withered.png");
    // 使用装饰器链初始化
    typeDecorator->initialize(this, tileMap, cropsLayer, tile, st);
    // 酸菜直接设置贴图，不需要根据阶段选择
    this->setSpriteFrame("withered.png");
    if (!this->getTexture()) {
        CCLOG("Failed to load sprite!");
    }
    delete typeDecorator;
}

// 胡萝卜类 - 使用装饰器模式
Carrot::Carrot(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st){
    // 创建装饰器链：Base -> Type -> Season -> Stage
    // 注意：Type必须在Stage之前，因为Stage需要访问Type设置的stageImages
    BaseCropInitializer* base = new BaseCropInitializer();
    TypeDecorator* typeDecorator = new TypeDecorator(base, CropsType::Carrot, 
                                                      "carrot_1.png", "carrot_2.png", "carrot_3.png");
    SeasonDecorator* seasonDecorator = new SeasonDecorator(typeDecorator, Season::Spring);
    StageDecorator* stageDecorator = new StageDecorator(seasonDecorator, { 0, 3, 5 });
    // 使用装饰器链初始化
    stageDecorator->initialize(this, tileMap, cropsLayer, tile, st);
    delete stageDecorator;  // 装饰器会递归删除整个链
}

Garlic::Garlic(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) {
    // 创建装饰器链：Base -> Type -> Season -> Stage
    BaseCropInitializer* base = new BaseCropInitializer();
    TypeDecorator* typeDecorator = new TypeDecorator(base, CropsType::Garlic, 
                                                      "garlic_1.png", "garlic_2.png", "garlic_3.png");
    SeasonDecorator* seasonDecorator = new SeasonDecorator(typeDecorator, Season::Spring);
    StageDecorator* stageDecorator = new StageDecorator(seasonDecorator, { 0, 4, 7 });
    // 使用装饰器链初始化
    stageDecorator->initialize(this, tileMap, cropsLayer, tile, st);
    delete stageDecorator;
}

Potato::Potato(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) {
    // 创建装饰器链：Base -> Type -> Season -> Stage
    BaseCropInitializer* base = new BaseCropInitializer();
    TypeDecorator* typeDecorator = new TypeDecorator(base, CropsType::Potato, 
                                                      "potato_1.png", "potato_2.png", "potato_3.png");
    SeasonDecorator* seasonDecorator = new SeasonDecorator(typeDecorator, Season::Spring);
    StageDecorator* stageDecorator = new StageDecorator(seasonDecorator, { 0, 3, 5 });
    // 使用装饰器链初始化
    stageDecorator->initialize(this, tileMap, cropsLayer, tile, st);
    delete stageDecorator;
}

Corn::Corn(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) {
    // 创建装饰器链：Base -> Type -> Season -> Stage
    BaseCropInitializer* base = new BaseCropInitializer();
    TypeDecorator* typeDecorator = new TypeDecorator(base, CropsType::Corn, 
                                                      "corn_1.png", "corn_2.png", "corn_3.png");
    SeasonDecorator* seasonDecorator = new SeasonDecorator(typeDecorator, Season::Summer);
    StageDecorator* stageDecorator = new StageDecorator(seasonDecorator, { 0, 5, 8 });
    // 使用装饰器链初始化
    stageDecorator->initialize(this, tileMap, cropsLayer, tile, st);
    delete stageDecorator;
}

Melon::Melon(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) {
    // 创建装饰器链：Base -> Type -> Season -> Stage
    BaseCropInitializer* base = new BaseCropInitializer();
    TypeDecorator* typeDecorator = new TypeDecorator(base, CropsType::Melon, 
                                                      "melon_1.png", "melon_2.png", "melon_3.png");
    SeasonDecorator* seasonDecorator = new SeasonDecorator(typeDecorator, Season::Summer);
    StageDecorator* stageDecorator = new StageDecorator(seasonDecorator, { 0, 7, 12 });
    // 使用装饰器链初始化
    stageDecorator->initialize(this, tileMap, cropsLayer, tile, st);
    delete stageDecorator;
}

Tomato::Tomato(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) {
    // 创建装饰器链：Base -> Type -> Season -> Stage
    BaseCropInitializer* base = new BaseCropInitializer();
    TypeDecorator* typeDecorator = new TypeDecorator(base, CropsType::Tomato, 
                                                      "tomato_1.png", "tomato_2.png", "tomato_3.png");
    SeasonDecorator* seasonDecorator = new SeasonDecorator(typeDecorator, Season::Summer);
    StageDecorator* stageDecorator = new StageDecorator(seasonDecorator, { 0, 4, 7 });
    // 使用装饰器链初始化
    stageDecorator->initialize(this, tileMap, cropsLayer, tile, st);
    delete stageDecorator;
}

Cabbage::Cabbage(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) {
    // 创建装饰器链：Base -> Type -> Season -> Stage
    BaseCropInitializer* base = new BaseCropInitializer();
    TypeDecorator* typeDecorator = new TypeDecorator(base, CropsType::Cabbage, 
                                                      "cabbage_1.png", "cabbage_2.png", "cabbage_3.png");
    SeasonDecorator* seasonDecorator = new SeasonDecorator(typeDecorator, Season::Autumn);
    StageDecorator* stageDecorator = new StageDecorator(seasonDecorator, { 0, 3, 5 });
    // 使用装饰器链初始化
    stageDecorator->initialize(this, tileMap, cropsLayer, tile, st);
    delete stageDecorator;
}

Eggplant::Eggplant(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) {
    // 创建装饰器链：Base -> Type -> Season -> Stage
    BaseCropInitializer* base = new BaseCropInitializer();
    TypeDecorator* typeDecorator = new TypeDecorator(base, CropsType::Eggplant, 
                                                      "eggplant_1.png", "eggplant_2.png", "eggplant_3.png");
    SeasonDecorator* seasonDecorator = new SeasonDecorator(typeDecorator, Season::Autumn);
    StageDecorator* stageDecorator = new StageDecorator(seasonDecorator, { 0, 6, 9 });
    // 使用装饰器链初始化
    stageDecorator->initialize(this, tileMap, cropsLayer, tile, st);
    delete stageDecorator;
}

Pumpkin::Pumpkin(TMXTiledMap* tileMap, Layer* cropsLayer, Vec2 tile, Stage st) {
    // 创建装饰器链：Base -> Type -> Season -> Stage
    BaseCropInitializer* base = new BaseCropInitializer();
    TypeDecorator* typeDecorator = new TypeDecorator(base, CropsType::Pumpkin, 
                                                      "pumpkin_1.png", "pumpkin_2.png", "pumpkin_3.png");
    SeasonDecorator* seasonDecorator = new SeasonDecorator(typeDecorator, Season::Autumn);
    StageDecorator* stageDecorator = new StageDecorator(seasonDecorator, { 0, 5, 8 });
    // 使用装饰器链初始化
    stageDecorator->initialize(this, tileMap, cropsLayer, tile, st);
    delete stageDecorator;
}