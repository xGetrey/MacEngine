//
//  Audio.h
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 11. 29..
//

#pragma once
#include <cstdint>

namespace Engine {

struct Sound {
    uint32_t id = 0;
    float length = 0.0f;
};

Sound LoadSound(const char* path);
void PlaySound(Sound sound);
void StopSound(Sound sound);
void SetSoundVolume(Sound sound, float volume);
void UnloadSound(Sound sound);
void StopAllSounds();
bool IsSoundPlaying(Sound sound);
void PauseSound(Sound sound);
void ResumeSound(Sound sound);

}
