//
//  Sprite.h
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 04..
//

#pragma once

#include "../../Renderer/Texture/Texture.h"
#include "../SpriteSheet/SpriteSheet.h"

namespace Engine {

struct Sprite {
    float width;
    float height;
    float angle;
    bool flipX = false;
    bool flipY = false;
    Vector2 origin;
    Color tint;
    Texture texture;
    Rect source;
    
    Sprite(Texture texture);
    Sprite(const SpriteSheet& sheet, int column, int row);
    
    virtual ~Sprite() = default;
    virtual void draw(Vector2 position) const;
    
    void lookAt(Vector2 position, Vector2 target, float offset = 0.0f);
    void setScale(float scale);
    void resetSize();
    Rect getBounds(Vector2 position) const;
    
};

}

