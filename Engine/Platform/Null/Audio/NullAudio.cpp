//
//  NullAudio.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 16..
//

#include "../../../Core/Audio/Audio.h"
#include <iostream>

namespace Engine {

Sound LoadSound(const char* path) {
    std::cerr << "LoadSound: audio is not supported on this platform yet: " << path << std::endl;
    return Sound{};
}

void PlaySound(Sound sound) {
    (void)sound;
}

void StopSound(Sound sound) {
    (void)sound;
}

void SetSoundVolume(Sound sound, float volume) {
    (void)sound;
    (void)volume;
}

void UnloadSound(Sound sound) {
    (void)sound;
}

void StopAllSounds() {
}

bool IsSoundPlaying(Sound sound) {
    (void)sound;
    return false;
}

void PauseSound(Sound sound) {
    (void)sound;
}

void ResumeSound(Sound sound) {
    (void)sound;
}

}
