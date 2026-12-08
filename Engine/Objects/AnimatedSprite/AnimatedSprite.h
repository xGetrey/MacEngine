//
// Created by gulyas.peter.istvan on 2026. 12. 08.
//

#pragma once

#include <map>

#include "../SpriteSheet/SpriteSheet.h"
#include "../../Renderer/Texture/Texture.h"

namespace Engine {
    struct AnimatedSprite : SpriteSheet {
        float timer;
        float speed;
        std::map<std::string, int[2]> clips;

        AnimatedSprite(Texture texture, float speed, int rows, int columns);
    };
}
