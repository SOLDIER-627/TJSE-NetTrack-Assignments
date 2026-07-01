#include "person.h"
USING_NS_CC;

void AnimationComponent::init()
{
    _front = create("front");
    _back  = create("back");
    _left  = create("left");
    _right = create("right");
}

Animate* AnimationComponent::create(const std::string& direction)
{
    auto animation = Animation::create();

    for (int i = 1; i <= 4; ++i)
    {
        std::string frame =
            "/person/person_" + direction + "_" + std::to_string(i) + ".png";
        animation->addSpriteFrameWithFile(frame);
    }

    animation->setDelayPerUnit(0.1f);
    animation->setRestoreOriginalFrame(true);
    animation->setLoops(-1); // 循环

    return Animate::create(animation);
}

void AnimationComponent::play(Sprite* sprite, const Vec2& delta)
{
    if (!sprite || sprite->getNumberOfRunningActions() > 0)
        return;

    if (delta.x > 0)       sprite->runAction(_right);
    else if (delta.x < 0)  sprite->runAction(_left);
    else if (delta.y > 0)  sprite->runAction(_back);
    else if (delta.y < 0)  sprite->runAction(_front);
}

void AnimationComponent::stop(Sprite* sprite, const Vec2& delta)
{
    if (!sprite) return;

    sprite->stopAllActions();

    if (delta.x > 0)       sprite->setTexture("/person/person_right_1.png");
    else if (delta.x < 0)  sprite->setTexture("/person/person_left_1.png");
    else if (delta.y > 0)  sprite->setTexture("/person/person_back_1.png");
    else if (delta.y < 0)  sprite->setTexture("/person/person_front_1.png");
}

void CameraComponent::update(const MoveContext& ctx)
{
    if (!ctx.map) return;

    Vec2 newMapPos = ctx.map->getPosition() - ctx.delta;
    ctx.map->setPosition(newMapPos);
}

bool CollisionComponent::canMove(const MoveContext& ctx)
{
    if (!ctx.sprite || !ctx.map) return false;

    Vec2 currentPos = ctx.sprite->getPosition();
    Vec2 targetPos  = currentPos + ctx.delta;

    // 世界坐标 → 瓦片坐标
    Vec2 tileCoord =
        convertWorldToTileCoord(targetPos, ctx.map->getPosition());

    // 物体阻挡
    if (is_have_object(tileCoord - Vec2(0, 1)))
        return false;

    auto floorLayer = ctx.map->getLayer("floor");
    if (!floorLayer) return false;

    tileCoord.y = ctx.map->getMapSize().height - tileCoord.y;
    int gid = floorLayer->getTileGIDAt(tileCoord);

    return gid != 0;
}

