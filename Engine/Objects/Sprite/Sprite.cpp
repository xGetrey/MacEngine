//
//  Sprite.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 04..
//

#include "Sprite.h"

namespace Engine {

Sprite::Sprite(Texture texture) : texture(texture) {
    source = Rect(0.0f, 0.0f, texture.width, texture.height);
    width = texture.width;
    height = texture.height;
    angle = 0.0f;
    origin = {0.5, 0.5};
    tint = {255, 255, 255};
}

Sprite::Sprite(const SpriteSheet& sheet, int row, int column) : texture(sheet.texture) {
    source = sheet.getCell(row, column);
    width = source.getWidth();
    height = source.getHeight();
    angle = 0.0f;
    origin = {0.5, 0.5};
    tint = {255, 255, 255};
}

void Sprite::draw(Vector2 position) const {
    Rect src = Rect(source.getX(), source.getY(), flipX ? -source.getWidth() : source.getWidth(), flipY ? -source.getHeight() : source.getHeight());
    Rect dest = Rect(position, width, height);
    Vector2 pixelOrigin = Vector2(origin.x * width, origin.y * height);
    DrawTexturePro(texture, src, dest, pixelOrigin, angle, tint);
}

void Sprite::lookAt(Vector2 position, Vector2 target, float offset) {
    angle = (target - position).angle() + offset;
}

void Sprite::setScale(float scale) {
    width = source.getWidth() * scale;
    height = source.getHeight() * scale;
}

void Sprite::resetSize() {
    width = source.getWidth();
    height = source.getHeight();
}

Rect Sprite::getBounds(Vector2 position) const {
    Vector2 pivot(origin.x * width, origin.y * height);

    Vector2 corners[4] = {
        Vector2(0.0f, 0.0f) - pivot,
        Vector2(width, 0.0f) - pivot,
        Vector2(0.0f, height) - pivot,
        Vector2(width, height) - pivot
    };

    float minX = corners[0].rotated(angle).x + position.x;
    float minY = corners[0].rotated(angle).y + position.y;
    float maxX = minX;
    float maxY = minY;

    for (Vector2 corner : corners) {
        Vector2 p = corner.rotated(angle) + position;
        minX = std::min(minX, p.x);
        minY = std::min(minY, p.y);
        maxX = std::max(maxX, p.x);
        maxY = std::max(maxY, p.y);
    }

    return Rect(minX, minY, maxX - minX, maxY - minY);
}

}
