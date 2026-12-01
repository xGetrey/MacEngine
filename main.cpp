//
//  main.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 11. 27..
//

#include "Engine/MacEngine.h"
#include <string>

using namespace Engine;

int main() {
    Window window = Window(800, 300, "Text input test");
    window.SetBackgroundColor({30, 30, 40, 255});

    std::string text;
    
    Sound test = LoadSound("test.mp3");
    Sound sub = LoadSound("/System/Library/Sounds/Submarine.aiff");

    while (!window.ShouldClose()) {
        window.PollEvents();

        text += GetTextPressed();
        if (IsKeyPressedRepeat(Key::Backspace)) PopUtf8(text);
        if (IsKeyPressed(Key::Enter)) text.clear();
        
        if (IsKeyPressed(Key::K)) {
            PlaySound(sub);
        }
        
        if (IsKeyPressed(Key::S)) {
            StopSound(sub);
        }
        
        if (IsKeyPressed(Key::Space)) PlaySound(sub);
        if (IsKeyPressed(Key::S)) StopSound(sub);

        BeginDraw();
        DrawText("Type something:", {20.0f, 40.0f}, 24.0f, Color(180, 180, 180, 255));
        DrawText(text + "_", {20.0f, 100.0f}, 32.0f, Color(255, 255, 255, 255));
        DrawText("Backspace: delete   Enter: clear", {20.0f, 240.0f}, 16.0f, Color(120, 120, 120, 255));
        DrawText("Letters: " + std::to_string(Utf8Length(text)) + "   Bytes: " + std::to_string(text.size()), {20.0f, 200.0f}, 16.0f, Color(120, 120, 120, 255));
        EndDraw();
    }

    return 0;
}
