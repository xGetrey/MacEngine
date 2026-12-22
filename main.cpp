//
//  main.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 11. 27..
//

#include "Engine/MacEngine.h"
#include <string>
#include <iostream>

using namespace Engine;

static const char* KeyName(Key key) {
    static const char* names[] = {
        "Unknown",
        "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M",
        "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z",
        "Num0", "Num1", "Num2", "Num3", "Num4", "Num5", "Num6", "Num7", "Num8", "Num9",
        "Space", "Enter", "Escape", "Tab", "Backspace",
        "Left", "Right", "Up", "Down",
        "LeftShift", "RightShift", "LeftControl", "RightControl",
        "LeftOption", "RightOption", "LeftCommand", "RightCommand",
        "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12"
    };
    static_assert(sizeof(names) / sizeof(names[0]) == static_cast<int>(Key::Count), "KeyName list does not match Key");
    return names[static_cast<int>(key)];
}

static void PrintKeyEvents() {
    for (int i = 1; i < static_cast<int>(Key::Count); i++) {
        Key key = static_cast<Key>(i);
        if (IsKeyPressed(key)) std::cout << "Key pressed:  " << KeyName(key) << std::endl;
        if (IsKeyReleased(key)) std::cout << "Key released: " << KeyName(key) << std::endl;
        if (IsPhysicalKeyPressed(key)) std::cout << "  Physical pressed:  " << KeyName(key) << std::endl;
        if (IsPhysicalKeyReleased(key)) std::cout << "  Physical released: " << KeyName(key) << std::endl;
    }
}

int main() {
    Window window = Window(800, 300, "Text input test");
    window.SetBackgroundColor({30, 100, 40, 150});
    window.SetResizable(true);
    window.SetMiniaturizable(true);
    window.SetMiniaturizable(false);
    //window.SetClosable(false);

    std::string text;
    
    Sound test = LoadSound("test.mp3");
    Sound sub = LoadSound("/System/Library/Sounds/Submarine.aiff");

    std::cout << DisplayMetrics.GetDisplayHz() << std::endl;
    std::cout << DisplayMetrics.isHDRSupported() << std::endl;
    std::cout << DisplayMetrics.GetDisplayID() << std::endl;
    std::cout << DisplayMetrics.GetScaleFactor() << std::endl;


    
    SetSoundVolume(sub, 0.25f);

    while (!window.ShouldClose()) {
        window.PollEvents();
        PrintKeyEvents();

        text += GetTextPressed();
        if (IsKeyPressedRepeat(Key::Backspace)) PopUtf8(text);
        if (IsKeyPressed(Key::Enter)) text.clear();
        
        if (IsKeyPressed(Key::K) && !IsSoundPlaying(sub)) {
            std::cout << "K" << std::endl;
            PlaySound(sub);
        }
        
        if (IsKeyPressed(Key::G)) {
            PlaySound(test);
        }
        
        if (IsKeyPressed(Key::S)) {
            StopSound(sub);
        }
        
        if (IsKeyPressed(Key::A)) {
            StopAllSounds();
        }
        
        if (IsKeyPressed(Key::Space)) PlaySound(sub);
        if (IsKeyPressed(Key::S)) StopSound(sub);
        if (IsKeyPressed(Key::Num1)) SetSoundVolume(sub, 0.2f);
        if (IsKeyPressed(Key::Num2)) SetSoundVolume(sub, 1.0f);

        if (IsKeyDown(Key::LeftCommand) && IsKeyPressed(Key::S)) {
            std::cout << "Save" << std::endl;
        }

        BeginDraw();
        DrawText("Type something:", {20.0f, 40.0f}, 24.0f, Color(180, 180, 180, 255));
        DrawText(text + "_", {20.0f, 100.0f}, 32.0f, Color(255, 255, 255, 255));
        DrawText("Backspace: delete   Enter: clear", {20.0f, 240.0f}, 16.0f, Color(120, 120, 120, 255));
        DrawText("Letters: " + std::to_string(Utf8Length(text)) + "   Bytes: " + std::to_string(text.size()), {20.0f, 200.0f}, 16.0f, Color(120, 120, 120, 255));
        EndDraw();
    }
    
    UnloadSound(test);
    UnloadSound(sub);

    return 0;
}
