//
//  MacAudio.mm
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 11. 29..
//

#import <AVFoundation/AVFoundation.h>
#include "../../../Core/Audio/Audio.h"
#include <unordered_map>
#include <vector>
#include <chrono>
#include <iostream>
#include <algorithm>

namespace {
constexpr int StartVoices = 8;
constexpr int MaxVoices = 64;

std::vector<AVAudioPlayerNode*> s_Voices;
std::vector<uint32_t> s_VoiceSound;
std::vector<double> s_VoiceEndTime;
std::vector<bool> s_VoicePaused;
std::vector<double> s_VoiceRemaining;

AVAudioEngine* s_Engine = nil;
AVAudioFormat* s_Format = nil;

struct SoundData {
    AVAudioPCMBuffer* buffer = nil;
    float volume = 1.0f;
};

std::unordered_map<uint32_t, SoundData> s_Sounds;
uint32_t s_NextSoundId = 1;

double Now() {
    return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

int AddVoice() {
    AVAudioPlayerNode* player = [[AVAudioPlayerNode alloc] init];
    [s_Engine attachNode:player];
    [s_Engine connect:player to:s_Engine.mainMixerNode format:s_Format];
    s_Voices.push_back(player);
    s_VoiceSound.push_back(0);
    s_VoiceEndTime.push_back(0.0);
    s_VoicePaused.push_back(false);
    s_VoiceRemaining.push_back(0.0);
    return static_cast<int>(s_Voices.size()) - 1;
}

bool EnsureEngine() {
    if (s_Engine) return true;
    
    s_Engine = [[AVAudioEngine alloc] init];
    double rate = [s_Engine.mainMixerNode outputFormatForBus:0].sampleRate;
    if (rate <= 0) rate = 44100;
    
    s_Format = [[AVAudioFormat alloc] initStandardFormatWithSampleRate:rate channels:2];
    
    for (int i = 0; i < StartVoices; i++) AddVoice();
    
    NSError* error = nil;
    
    if (![s_Engine startAndReturnError:&error]) {
        NSLog(@"Audio: could not start the audio engine: %@", error.localizedDescription);
        s_Voices.clear();
        s_VoiceSound.clear();
        s_VoiceEndTime.clear();
        s_VoicePaused.clear();
        s_VoiceRemaining.clear();
        s_Format = nil;
        s_Engine = nil;
        return false;
    }
    return true;
}

int FindVoice() {
    double now = Now();
    for (int i = 0; i < static_cast<int>(s_Voices.size()); i++) {
        if (!s_VoicePaused[i] && s_VoiceEndTime[i] <= now) return i;
    }

    if (static_cast<int>(s_Voices.size()) < MaxVoices) return AddVoice();

    int earliest = -1;
    for (int i = 0; i < static_cast<int>(s_Voices.size()); i++) {
        if (s_VoicePaused[i]) continue;
        if (earliest == -1 || s_VoiceEndTime[i] < s_VoiceEndTime[earliest]) earliest = i;
    }
    return earliest == -1 ? 0 : earliest;
}

AVAudioPCMBuffer* ConvertToEngineFormat(AVAudioPCMBuffer* source) {
    if ([source.format isEqual:s_Format]) return source;

    AVAudioConverter* converter = [[AVAudioConverter alloc] initFromFormat:source.format toFormat:s_Format];
    if (!converter) return nil;
    if (source.format.channelCount == 1) converter.channelMap = @[@0, @0];
    if (source.format.channelCount > 2) converter.downmix = YES;

    double ratio = s_Format.sampleRate / source.format.sampleRate;
    AVAudioFrameCount capacity = static_cast<AVAudioFrameCount>(source.frameLength * ratio) + 1024;
    AVAudioPCMBuffer* result = [[AVAudioPCMBuffer alloc] initWithPCMFormat:s_Format frameCapacity:capacity];

    __block bool consumed = false;
    NSError* error = nil;
    AVAudioConverterOutputStatus status = [converter convertToBuffer:result error:&error withInputFromBlock:^AVAudioBuffer*(AVAudioPacketCount, AVAudioConverterInputStatus* inputStatus) {
        if (consumed) {
            *inputStatus = AVAudioConverterInputStatus_EndOfStream;
            return nil;
        }
        consumed = true;
        *inputStatus = AVAudioConverterInputStatus_HaveData;
        return source;
    }];

    if (status == AVAudioConverterOutputStatus_Error) return nil;
    return result;
}

}

namespace Engine {

Sound LoadSound(const char* path) {
    Sound result;
    if (!EnsureEngine()) return result;

    NSURL* url = [NSURL fileURLWithPath:@(path)];
    NSError* error = nil;
    AVAudioFile* file = [[AVAudioFile alloc] initForReading:url error:&error];
    if (!file) {
        NSLog(@"LoadSound: could not open file: %s", path);
        return result;
    }

    AVAudioFrameCount frames = static_cast<AVAudioFrameCount>(file.length);
    if (frames == 0) {
        NSLog(@"LoadSound: file is empty: %s", path);
        return result;
    }

    AVAudioPCMBuffer* source = [[AVAudioPCMBuffer alloc] initWithPCMFormat:file.processingFormat frameCapacity:frames];
    if (![file readIntoBuffer:source error:&error]) {
        NSLog(@"LoadSound: could not read file: %s", path);
        return result;
    }

    AVAudioPCMBuffer* buffer = ConvertToEngineFormat(source);
    if (!buffer) {
        NSLog(@"LoadSound: could not convert file: %s", path);
        return result;
    }

    result.id = s_NextSoundId++;
    result.length = static_cast<float>(frames / file.processingFormat.sampleRate);
    s_Sounds[result.id] = SoundData{buffer, 1.0f};
    
    NSLog(@"LoadSound: loaded successfully: %s", path);
    
    return result;
}

void PlaySound(Sound sound) {
    auto it = s_Sounds.find(sound.id);
    if (it == s_Sounds.end() || !s_Engine) return;
    if (!s_Engine.isRunning) [s_Engine startAndReturnError:nil];
    
    int voice = FindVoice();
    
    AVAudioPlayerNode* player = s_Voices[voice];
    [player stop];
    player.volume = it->second.volume;
    [player scheduleBuffer:it->second.buffer completionHandler:nil];
    [player play];
    s_VoiceSound[voice] = sound.id;
    s_VoicePaused[voice] = false;

    double length = it->second.buffer.frameLength / s_Format.sampleRate;
    s_VoiceEndTime[voice] = Now() + length;
}

void StopSound(Sound sound) {
    if (sound.id == 0) return;
    
    for (int i = 0; i < static_cast<int>(s_Voices.size()); i++) {
        if (s_VoiceSound[i] != sound.id) continue;
        
        [s_Voices[i] stop];
        s_VoiceSound[i] = 0;
        s_VoiceEndTime[i] = 0.0;
        s_VoicePaused[i] = false;
    }
}

void UnloadSound(Sound sound) {
    if (sound.id == 0) return;
    StopSound(sound);
    s_Sounds.erase(sound.id);
    NSLog(@"UnloadSound: unloaded successfully");
}

void StopAllSounds() {
    for (int i = 0; i < static_cast<int>(s_Voices.size()); i++) {
        [s_Voices[i] stop];
        s_VoiceSound[i] = 0;
        s_VoiceEndTime[i] = 0.0;
        s_VoicePaused[i] = false;
    }
}

void SetSoundVolume(Sound sound, float volume) {
    auto it = s_Sounds.find(sound.id);
    if (it == s_Sounds.end()) return;

    volume = std::clamp(volume, 0.0f, 1.0f);
    it->second.volume = volume;

    for (int i = 0; i < static_cast<int>(s_Voices.size()); i++) {
        if (s_VoiceSound[i] == sound.id) s_Voices[i].volume = volume;
    }
}

bool IsSoundPlaying(Sound sound) {
    if (sound.id == 0) return false;
    
    double now = Now();
    
    for (int i = 0; i < static_cast<int>(s_Voices.size()); i++) {
        if (s_VoiceSound[i] == sound.id && !s_VoicePaused[i] && s_VoiceEndTime[i] > now) return true;
    }
    return false;
}

void PauseSound(Sound sound) {
    if (sound.id == 0) return;

    double now = Now();
    for (int i = 0; i < static_cast<int>(s_Voices.size()); i++) {
        if (s_VoiceSound[i] != sound.id || s_VoicePaused[i] || s_VoiceEndTime[i] <= now) continue;

        [s_Voices[i] pause];
        s_VoiceRemaining[i] = s_VoiceEndTime[i] - now;
        s_VoicePaused[i] = true;
    }
}

void ResumeSound(Sound sound) {
    if (sound.id == 0) return;

    double now = Now();
    for (int i = 0; i < static_cast<int>(s_Voices.size()); i++) {
        if (s_VoiceSound[i] != sound.id || !s_VoicePaused[i]) continue;

        [s_Voices[i] play];
        s_VoiceEndTime[i] = now + s_VoiceRemaining[i];
        s_VoicePaused[i] = false;
    }
}

}
