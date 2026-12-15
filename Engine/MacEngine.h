//
//  MacEngine.hpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 10. 25..
//

#pragma once

#include "Core/Window/Window.h"
#include "Core/Color/Color.h"
#include "Core/Display/DisplayMetrics.h"
#include "Core/Input/Input.h"
#include "Core/Utf8/Utf8.h"
#include "Core/Vector2/Vector2.h"
#include "Core/Time/Time.h"
#include "Core/Camera2D/Camera2D.h"
#include "Renderer/Renderer.h"
#include "Renderer/Shapes/Shapes.h"
#include "Renderer/Texture/Texture.h"
#include "Renderer/Text/Font.h"
#include "Core/Audio/Audio.h"
#include "Objects/Sprite/Sprite.h"
#include "Objects/SpriteSheet/SpriteSheet.h"
#include "Objects/AnimatedSprite/AnimatedSprite.h"

#ifdef __APPLE__
#include "Platform/Mac/WindowManager/Menubar/MenubarAPI.h"

namespace Engine {
using MenubarApi::BuildMenubar;
using MenubarApi::menuSection;
using MenubarApi::menuItem;
}
#endif

namespace Engine {

inline int GetWidth() {
    return Window::Get().GetWindowWidth();
}

inline int GetHeight() {
    return Window::Get().GetWindowHeight();
}

}
