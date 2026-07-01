/* ----- 实现主人公移动功能 ----- */
/*详见开发者手册*/
#include "person.h"
#include "../global.h"
#include "../totaltools.h"


extern Person leading_charactor;
extern NPC* npc1;

//这两条应该是宏定义

const int ONE_CELL = 1.0f;
const float SCALE_WORLD_TO_TILE = 16 * 3.5;

//应使用宏定义替换数字，但屏幕尺寸无法在编译时获得（获得为0）
const float HALF_TILED_WIDTH = 1024.0f / SCALE_WORLD_TO_TILE;
const float HALF_TILED_HEIGHT = 576.0f / SCALE_WORLD_TO_TILE;

/*
Vec2 convertWorldToTileCoord(const cocos2d::Vec2& worldPosition,const Vec2& Tiledposition) {
    Vec2 ScreenGap = worldPosition - Tiledposition;
    Vec2 TiledGap = ScreenGap / SCALE_WORLD_TO_TILE;
//    Vec2 TiledMiddle(32.0f, 32.0f);   
    return TiledGap;
}
*/




void Person::moveTileMap(const cocos2d::Vec2& playerPosition, TMXTiledMap* tileMap)
{
    // 移动瓦片地图
    tileMap->setPosition(playerPosition);
}

Animation* Person::createAnimations(const std::string& direction)
{

    auto animation = Animation::create();
    // 创建一个数组，存储动画的每一帧
    Vector<SpriteFrame*> frames;

    // 加载4张图片并添加到帧数组中
    for (int i = 1; i <= 4; i++) {
        std::string frameName = "/person/person_" + direction + "_" + std::to_string(i) + ".png";
        animation->addSpriteFrameWithFile(frameName);
        
    }
    animation->setDelayPerUnit(0.1f);
    animation->setRestoreOriginalFrame(true);

    animation->setLoops(-1); // 设置为播放一次

    return animation;
   
}


void Person::move(const Vec2& delta)
{
    TMXTiledMap* map = findCurrentMap();
    if (!map || !_sprite) return;

    MoveContext ctx{ _sprite, map, delta };

    // 播放动画
    _animation.play(_sprite, delta);

    // 碰撞检测
    if (!_collision.canMove(ctx))
        return;

    // 移动人物
    Vec2 newPos = _sprite->getPosition() + delta;
    auto moveAction = MoveTo::create(0.2f, newPos);
    _sprite->runAction(moveAction);

    // 相机 / 地图移动
    _camera.update(ctx);

    // 交互
    Vec2 tilePos =
        convertWorldToTileCoord(newPos, map->getPosition());
    _interaction.update(tilePos);
}

void Person::stop(const Vec2& delta)
{
    _animation.stop(_sprite, delta);
}

