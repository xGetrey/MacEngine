//
//  NullRenderer.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 16..
//

#include "../../../Renderer/Renderer.h"
#include "../../../Renderer/Batch/RenderBatch.h"
#include "../../../Renderer/Texture/Texture.h"
#include <iostream>

namespace {
int s_Antialiasing = 1;
uint32_t s_NextTextureId = 1;
}

namespace Engine {
namespace Internal {

bool Renderer_Init(void* nativeWindow) {
    (void)nativeWindow;
    return true;
}

}

void SetClearColor(const Color& color) {
    (void)color;
}

void SetAntialiasing(int samples) {
    s_Antialiasing = samples < 1 ? 1 : samples;
}

int GetAntialiasing() {
    return s_Antialiasing;
}

void Present() {
    Internal::Batch_Clear();
}

Texture LoadTexture(const char* path) {
    std::cerr << "LoadTexture: image loading is not supported on this platform yet: " << path << std::endl;
    return Texture{};
}

Texture LoadTextureFromPixels(const uint8_t* rgba, int width, int height) {
    Texture result;
    if (!rgba || width <= 0 || height <= 0) return result;

    result.id = s_NextTextureId++;
    result.width = width;
    result.height = height;
    return result;
}

void UnloadTexture(Texture& texture) {
    texture = Texture{};
}

}
