//
//  NullWindow.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 16..
//

#include "../../../Core/Window/Window.h"
#include "../../../Core/Time/Time.h"
#include "../../../Core/Input/Input.h"
#include "../../../Renderer/Renderer.h"
#include <iostream>

namespace Engine {

struct Window::Impl {
    int width = 0;
    int height = 0;
    bool resizable = false;
    bool closable = true;
    bool miniaturizable = false;
};

Window::Window(int width, int height, const std::string& title) : m_Impl(std::make_unique<Impl>()) {
    s_Instance = this;
    m_Impl->width = width;
    m_Impl->height = height;

    std::cerr << "[MacEngine] This platform has no window support yet, \"" << title
              << "\" runs without a window." << std::endl;

    Internal::Renderer_Init(nullptr);
    Internal::Time_Init();
    SetTargetFps(60);
}

Window::~Window() {
    if (s_Instance == this) s_Instance = nullptr;
}

Window::Window(Window&&) noexcept = default;
Window& Window::operator=(Window&&) noexcept = default;

bool Window::ShouldClose() const {
    return !m_Impl;
}

void Window::PollEvents() {
    Internal::Time_BeginFrame();
    Internal::Input_BeginFrame();
}

void Window::SetBackgroundColor(const Color& color) {
    SetClearColor(color);
}

void Window::SetResizable(bool resizable) {
    if (m_Impl) m_Impl->resizable = resizable;
}

void Window::SetClosable(bool closable) {
    if (m_Impl) m_Impl->closable = closable;
}

void Window::SetMiniaturizable(bool miniaturizable) {
    if (m_Impl) m_Impl->miniaturizable = miniaturizable;
}

bool Window::IsResizable() const {
    return m_Impl ? m_Impl->resizable : false;
}

bool Window::IsClosable() const {
    return m_Impl ? m_Impl->closable : false;
}

bool Window::IsMiniaturizable() const {
    return m_Impl ? m_Impl->miniaturizable : false;
}

int Window::GetWindowWidth() const {
    return m_Impl ? m_Impl->width : 0;
}

int Window::GetWindowHeight() const {
    return m_Impl ? m_Impl->height : 0;
}

bool Window::SetIcon(const std::string filepath) {
    (void)filepath;
    return false;
}

}
