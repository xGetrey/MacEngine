//
//  Renderer.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 11. 18..
//

#include "Renderer.h"
#include <iostream>
#include "Batch/RenderBatch.h"

namespace {
bool s_Drawing = false;
bool s_CameraActive = false;
}

namespace Engine {

void BeginDraw() {
    if (s_Drawing) {
        std::cerr << "[Renderer] BeginDraw() called twice without EndDraw()!" << std::endl;
    }
    s_Drawing = true;
}

void EndDraw() {
    if (!s_Drawing) {
        std::cerr << "[Renderer] EndDraw() called without BeginDraw()!" << std::endl;
    }
    if (s_CameraActive) {
        std::cerr << "[Renderer] EndCamera() is missing, closed automatically." << std::endl;
        EndCamera();
    }
    s_Drawing = false;
    Present();
}

void BeginCamera(const Camera2D& camera) {
    if (!s_Drawing) {
        std::cerr << "[Renderer] BeginCamera() called before BeginDraw()!" << std::endl;
    }
    if (s_CameraActive) {
        std::cerr << "[Renderer] BeginCamera() called twice without EndCamera()!" << std::endl;
    }
    Internal::Batch_SetCamera(camera);
    s_CameraActive = true;
}

void EndCamera() {
    if (!s_CameraActive) {
        std::cerr << "[Renderer] EndCamera() called without BeginCamera()!" << std::endl;
    }
    Internal::Batch_ResetCamera();
    s_CameraActive = false;
}

namespace Internal {
bool Renderer_IsDrawing() {
    return s_Drawing;
}
}

}
