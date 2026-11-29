//
//  main.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 11. 27..
//

#include "Engine/MacEngine.h"

using namespace Engine;

int main() {
    Window window = Window(800, 600, "My Game");

    Vector2 pos = Vector2(400.0f, 300.0f);

    while (!window.ShouldClose()) {
        window.PollEvents();

        if (IsPhysicalKeyDown(Key::A)) pos.x -= 300.0f * GetDeltaTime();
        if (IsPhysicalKeyDown(Key::D)) pos.x += 300.0f * GetDeltaTime();

        BeginDraw();
        DrawCircle(pos, 30.0f, Color(255, 200, 0, 255));
        DrawText("Move with A / D", {20.0f, 20.0f}, 24.0f, Color(255, 255, 255, 255));
        EndDraw();
    }

    return 0;
}
