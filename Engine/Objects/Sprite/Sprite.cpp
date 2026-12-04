//
//  Sprite.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 04..
//

#include "Sprite.h"

namespace Engine {

Sprite::Sprite(Texture texture) : texture(texture) {
    width = texture.width;
    height = texture.height;
    angel = 0.0f;
    origin = {0.5, 0.5};
    tint = {255, 255, 255};
}

void Sprite::draw(Vector2 position) const {
    float texW = static_cast<float>(texture.width);
    float texH = static_cast<float>(texture.height);
    
    Rect source = Rect(0.0f, 0.0f, flipX ? -texW : texW, flipY ? -texH : texH);
    Rect dest = Rect(position, width, height);
    
    Vector2 pixelOrigin = Vector2(origin.x * width, origin.y * height);
    
    DrawTexturePro(texture, source, dest, origin, angel, tint);
}

}
