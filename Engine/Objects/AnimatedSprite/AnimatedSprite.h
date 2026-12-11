//
// Created by gulyas.peter.istvan on 2026. 12. 08.
//

#pragma once

#include <string>
#include <vector>

#include "../../Core/Time/Time.h"
#include "../Sprite/Sprite.h"
#include "../SpriteSheet/SpriteSheet.h"

namespace Engine {

struct AnimationClip {
    std::string name;
    int row;
    int frameCount;
    float fps;
    bool loop;
};

struct AnimatedSprite : Sprite {
    SpriteSheet sheet;
    std::vector<AnimationClip> clips;
    int currentClip = -1;
    int currentFrame = 0;
    int loopCount = 0;
    float timer = 0.0f;
    float speed = 1.0f;
    bool run = false;

    AnimatedSprite(const SpriteSheet& sheet);

    void addClip(const std::string& name, int row, int frameCount, float fps, bool loop = true);
    void play(const std::string& name);
    void update();
    void stop();
    void pause();
    void resume();
    bool isPlaying() const;
    bool isFinished() const;
    void setFrame(int frame);
};

}
