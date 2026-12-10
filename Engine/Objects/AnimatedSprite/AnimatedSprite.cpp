//
// Created by gulyas.peter.istvan on 2026. 12. 08.
//

#include "AnimatedSprite.h"

namespace Engine {

AnimatedSprite::AnimatedSprite(const SpriteSheet& sheet) : Sprite(sheet, 0, 0), sheet(sheet) { }

void AnimatedSprite::addClip(const std::string &name, int row, int frameCount, float fps, bool loop) {
    for (auto& clip : clips) {
        if (clip.name == name) {
            return;
        }
    }
    clips.push_back(AnimationClip(name, row, frameCount, fps, loop));
}

void AnimatedSprite::update() {
    if (currentClip < 0) return;

    const AnimationClip& clip = clips[currentClip];
    float frameTime = 1.0f / clip.fps;

    timer += GetDeltaTime();

    while (timer >= frameTime) {
        timer -= frameTime;
        currentFrame++;

        if (currentFrame >= clip.frameCount) {
            currentFrame = clip.loop ? 0 : clip.frameCount - 1;
        }
    }

    source = sheet.getCell(clip.row, currentFrame);
}

void AnimatedSprite::play(const std::string &name) {
    for (int i = 0; i < clips.size(); i++) {
        if (clips[i].name == name) {
            if (currentClip == i) return;
            currentClip = i;
            currentFrame = 0;
            timer = 0.0f;
            return;
        }
    }
}

}
