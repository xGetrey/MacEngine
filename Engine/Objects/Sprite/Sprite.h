//
//  Sprite.h
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 04..
//

#pragma once

#include "../../Renderer/Texture/Texture.h"

namespace Engine {

struct Sprite {
    float width;
    float height;
    float angel;
    bool flipX = false;
    bool flipY = false;
    Vector2 origin;
    Color tint;
    Texture texture;
    
    Sprite(Texture texture);
    
    virtual ~Sprite() = default;
    virtual void draw(Vector2 position) const;
    
};

}

