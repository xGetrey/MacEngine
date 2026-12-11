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
    if (currentClip < 0 || !run) return;

    const AnimationClip& clip = clips[currentClip];
    float frameTime = 1.0f / (clip.fps * speed);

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
            run = true;
            if (currentClip == i) return;
            currentClip = i;
            currentFrame = 0;
            timer = 0.0f;
            return;
        }
    }
}

void AnimatedSprite::stop() {
    run = false;
    currentFrame = 0;
    source = sheet.getCell(clips[currentClip].row, currentFrame);
}

void AnimatedSprite::pause() {
    run = false;
}

void AnimatedSprite::resume() {
    run = true;
}

bool AnimatedSprite::isPlaying() const {
    return run;
}

bool AnimatedSprite::isFinished() const {
    if (currentClip < 0) return false;
    const AnimationClip& clip = clips[currentClip];
    return !clip.loop && currentFrame == clip.frameCount - 1;
}

void AnimatedSprite::setFrame(int frame) {
    currentFrame = frame;
    source = sheet.getCell(clips[currentClip].row, currentFrame);
}

}
