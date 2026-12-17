//
//  OpenGLRenderer.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 16..
//

#include <iostream>

#include <windows.h>
#include <GL/gl.h>

#include "../../../Renderer/Renderer.h"
#include "../../../Renderer/Batch/RenderBatch.h"
#include "../../../Renderer/Texture/Texture.h"

namespace {
    int s_Antialiasing = 1;
    HWND s_Window = nullptr;
    HDC s_DC = nullptr;
    HGLRC s_Context = nullptr;
    Engine::Color s_ClearColor;
    uint32_t s_NextTextureId = 1;
}

namespace Engine {
    namespace Internal {

        bool Renderer_Init(void* nativeWindow) {
            s_Window = static_cast<HWND>(nativeWindow);
            s_DC = GetDC(s_Window);

            PIXELFORMATDESCRIPTOR pfd = {};
            pfd.nSize = sizeof(pfd);
            pfd.nVersion = 1;
            pfd.dwFlags = PFD_DRAW_TO_WINDOW | PFD_SUPPORT_OPENGL | PFD_DOUBLEBUFFER;
            pfd.iPixelType = PFD_TYPE_RGBA;
            pfd.cColorBits = 32;
            pfd.iLayerType = PFD_MAIN_PLANE;

            int format = ChoosePixelFormat(s_DC, &pfd);
            SetPixelFormat(s_DC, format, &pfd);

            s_Context = wglCreateContext(s_DC);
            wglMakeCurrent(s_DC, s_Context);

            std::cout << "OpenGL: " << reinterpret_cast<const char*>(glGetString(GL_VERSION)) << std::endl;
            std::cout << "GPU: " << reinterpret_cast<const char*>(glGetString(GL_RENDERER)) << std::endl;

            return true;

        }

    }

    void SetClearColor(const Color& color) {
        s_ClearColor = color;
    }

    void SetAntialiasing(int samples) {
        s_Antialiasing = samples < 1 ? 1 : samples;
    }

    int GetAntialiasing() {
        return s_Antialiasing;
    }

    void Present() {
        if (s_Context == nullptr) {
            Internal::Batch_Clear();
            return;
        }

        RECT rect;
        GetClientRect(s_Window, &rect);

        glViewport(0, 0, rect.right - rect.left, rect.bottom - rect.top);
        glClearColor(s_ClearColor.red, s_ClearColor.green, s_ClearColor.blue, s_ClearColor.alpha);
        glClear(GL_COLOR_BUFFER_BIT);
        SwapBuffers(s_DC);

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
