/* ----- 实现每一个动作的特效 ----- */
#include "person.h"
#include "tool.h"
#include "../totaltools.h"
#include "../definition.h"
#include "../Map/tree_new.h"
#include "../Map/stone.h"
#include "../Map/plough.h"
#include "../Map/crops_new.h"
#include "../Map/sundry.h"

// --- Tool Implementation ---

Tool::Tool() : _name(""), _level(1), _attackPower(0), _strategy(nullptr) {}

Tool::Tool(const std::string& name, int level, int attackPower) 
    : _name(name), _level(level), _attackPower(attackPower), _strategy(nullptr) 
{
    init(name, level, attackPower);
}

Tool::~Tool() {
    if (_strategy) {
        delete _strategy;
        _strategy = nullptr;
    }
}

bool Tool::init(const std::string& name, int level, int attackPower) {
    _name = name;
    _level = level;
    _attackPower = attackPower;
    
    // Factory method for strategy
    if (name == TOOL_AXE) {
        setStrategy(new AxeStrategy());
    } else if (name == TOOL_HAMMER) {
        setStrategy(new HammerStrategy());
    } else if (name == TOOL_DRAFT) {
        setStrategy(new HoeStrategy());
    } else if (name == TOOL_KETTLE) {
        setStrategy(new WaterStrategy());
    } else if (name == TOOL_FISHING_POLE) {
        setStrategy(new FishingStrategy());
    } else if (name.find("Seeds") != std::string::npos) { 
        setStrategy(new SeedStrategy(name));
    } else if (name == SEED_TREE) {
        setStrategy(new SeedStrategy(name));
    }
    
    return true;
}

void Tool::use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) {
    if (_strategy) {
        _strategy->use(person, targetTilePos, map);
    }
}

// --- ToolStrategy Implementations ---

void AxeStrategy::use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) {
    auto thing_on_map = getSpriteOnMap(targetTilePos);
    if (thing_on_map) {
        auto have_tree = dynamic_cast<TreeNew*>(thing_on_map);
        if (have_tree) {
            person->useTools();
            int damage = (person->toolLevel() > 1) ? ATTACK_LEVEL_TWO : ATTACK_LEVEL_ONE;
            have_tree->reduceHealth(damage);
        }
    }
}

void HammerStrategy::use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) {
    auto thing_on_map = getSpriteOnMap(targetTilePos);
    if (thing_on_map) {
        auto have_stone = dynamic_cast<Stone*>(thing_on_map);
        if (have_stone) {
            person->useTools();
            int damage = (person->toolLevel() > 1) ? ATTACK_LEVEL_TWO : ATTACK_LEVEL_ONE;
            have_stone->reduceHealth(damage);
        }
    }
}

void HoeStrategy::use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) {
    if (!is_have_object(targetTilePos) && !is_have_plough(targetTilePos)) {
        person->useTools();
        auto put_plough = map->getChildByName(PLOUGH_LAYER);
        auto put_plough_layer = dynamic_cast<Layer*>(put_plough);
        // Create Plough
        new Plough(map, put_plough_layer, targetTilePos, LandState::Tilled);
    }
}

void WaterStrategy::use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) {
    auto ploughLayer = dynamic_cast<Layer*>(map->getChildByName("PloughLayer"));
    if (ploughLayer) {
        for (auto child : ploughLayer->getChildren()) {
            Plough* plough = dynamic_cast<Plough*>(child);
            if (plough && plough->getTilePosition() == targetTilePos) {
                plough->water();
                person->useTools();
                break;
            }
        }
    }
}

void SeedStrategy::use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) {
    if (_seedName == SEED_TREE) {
         if (!is_have_object(targetTilePos) && !is_have_plough(targetTilePos)) {
             auto put_tree = map->getChildByName(OBJECT_LAYER);
             auto put_tree_layer = dynamic_cast<Layer*>(put_tree);
             new TreeNew(map, put_tree_layer, targetTilePos, TreeType::Maple, Stage::Childhood);
             
             if (person->MyBag.removeItem(item(_seedName)) == 0) {
                 delete person->getTool();
                 person->setTool(nullptr);
             }
         }
         return;
    }

    if (is_have_plough(targetTilePos)) {
        auto put_cabbage = map->getChildByName(CROPS_LAYER);
        auto put_cabbage_layer = dynamic_cast<Layer*>(put_cabbage);
        
        if (_seedName == SEED_CABBAGE) new Cabbage(map, put_cabbage_layer, targetTilePos);
        else if (_seedName == SEED_CARROT) new Carrot(map, put_cabbage_layer, targetTilePos);
        else if (_seedName == SEED_CORN) new Corn(map, put_cabbage_layer, targetTilePos);
        else if (_seedName == SEED_EGGPLANT) new Eggplant(map, put_cabbage_layer, targetTilePos);
        else if (_seedName == SEED_GARLIC) new Garlic(map, put_cabbage_layer, targetTilePos);
        else if (_seedName == SEED_MELON) new Melon(map, put_cabbage_layer, targetTilePos);
        else if (_seedName == SEED_POTATO) new Potato(map, put_cabbage_layer, targetTilePos);
        else if (_seedName == SEED_PUMPIN) new Pumpkin(map, put_cabbage_layer, targetTilePos);
        else if (_seedName == SEED_TOMATO) new Tomato(map, put_cabbage_layer, targetTilePos);
        
        if (person->MyBag.removeItem(item(_seedName)) == 0) {
            delete person->getTool();
            person->setTool(nullptr);
        }
    }
}

void FishingStrategy::use(Person* person, Vec2 targetTilePos, TMXTiledMap* map) {
    ::fishing(); 
}

void Person::useTools()
{
	if (currentTool == nullptr)
		return;
	auto currentScene = Director::getInstance()->getRunningScene();
	currentScene->removeChildByName("tool");
	currentTool->_toolsprite = Sprite::create("/tool/" + currentTool->getName() +
		std::to_string(currentTool->getLevel()) + ".png");
	currentScene->addChild(currentTool->_toolsprite, PERSON_LAYER);
	currentTool->_toolsprite->setPosition(getWorldPosition() + Vec2(48, 0));
	currentTool->_toolsprite->setScale(3.0f);
	currentTool->_toolsprite->setName("tool");

	//模拟动画效果
	auto rotateCounterClockwise = RotateBy::create(0.2f, -90.0f); // 逆时针旋转 45 度，耗时 0.5 秒
	auto pause = DelayTime::create(0.2f); // 暂停 1 秒
	auto rotateClockwise = RotateBy::create(0.2f, 90.0f); // 顺时针旋转 45 度，耗时 0.5 秒
	auto fade = FadeOut::create(0.1f);
	auto useSequence = Sequence::create(rotateClockwise, rotateCounterClockwise,
		rotateClockwise->clone(), pause, fade, nullptr);
	currentTool->_toolsprite->runAction(useSequence);

}

void Person::startFishing()
{
	if (currentTool == nullptr || currentTool->getName() != "fishing_pole")
		return;
	auto currentScene = Director::getInstance()->getRunningScene();
	currentScene->removeChildByName("tool");
	currentTool->_toolsprite = Sprite::create("/tool/fishing.png");
	currentScene->addChild(currentTool->_toolsprite, PERSON_LAYER);
	currentTool->_toolsprite->setPosition(getWorldPosition() + Vec2(36, 0));
	currentTool->_toolsprite->setScale(3.0f);
	currentTool->_toolsprite->setName("tool");

	//模拟动画效果
	auto rotateCounterClockwise = RotateBy::create(0.5f, -45.0f); // 逆时针旋转 90 度，耗时 0.5 秒
	auto pause = DelayTime::create(5.0f); // 暂停 1 秒
	auto rotateClockwise = RotateBy::create(0.5f, 75.0f); // 顺时针旋转 90 度，耗时 0.5 秒

	auto useSequence = Sequence::create(rotateClockwise, rotateCounterClockwise,
		rotateClockwise->clone(), pause, nullptr);
	currentTool->_toolsprite->runAction(useSequence);
}

void Person::endFishing()
{
	auto rotateCounterClockwise = RotateBy::create(0.f, -90.0f);
	auto pause = DelayTime::create(1.0f); // 暂停 1 秒
	auto fade = FadeOut::create(0.1f);
	auto useSequence = Sequence::create(rotateCounterClockwise, pause, fade, nullptr);
	currentTool->_toolsprite->runAction(useSequence);
}