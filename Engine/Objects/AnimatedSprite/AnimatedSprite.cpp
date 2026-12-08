//
// Created by gulyas.peter.istvan on 2026. 12. 08.
//

#include "AnimatedSprite.h"

namespace Engine {
    AnimatedSprite::AnimatedSprite(Texture texture, float speed, int rows, int columns) {
        this->texture = texture;
        this->speed = speed;
        this->rows = rows;
        this->columns = columns;
    }
}
