#include <MacEngine/MacEngine.h>
#include <string>
#include <vector>

using namespace Engine;

int main() {
    Window window = Window(960, 640, "Camera");
    window.SetBackgroundColor(Color(16, 20, 32));

    // The world is much bigger than the window. The camera shows a part of it.
    const float worldSize = 2000.0f;
    const float tileSize = 100.0f;
    const float playerSpeed = 300.0f;

    // The player's position is in world coordinates, not screen coordinates.
    Vector2 player = Vector2(worldSize / 2.0f, worldSize / 2.0f);
    std::vector<Vector2> markers;

    Camera2D camera;
    camera.target = player;
    camera.zoom = 1.0f;

    while (!window.ShouldClose()) {
        window.PollEvents();
        float dt = GetDeltaTime();

        // Collect the direction from WASD.
        Vector2 move = Vector2(0.0f, 0.0f);
        if (IsPhysicalKeyDown(Key::W)) move.y -= 1.0f;
        if (IsPhysicalKeyDown(Key::S)) move.y += 1.0f;
        if (IsPhysicalKeyDown(Key::A)) move.x -= 1.0f;
        if (IsPhysicalKeyDown(Key::D)) move.x += 1.0f;

        // normalized() makes the direction 1 long, so moving diagonally is not faster.
        if (move.length() > 0.0f) player += move.normalized() * playerSpeed * dt;

        // Q and E rotate the camera, R resets it.
        if (IsPhysicalKeyDown(Key::Q)) camera.rotation -= 60.0f * dt;
        if (IsPhysicalKeyDown(Key::E)) camera.rotation += 60.0f * dt;
        if (IsKeyPressed(Key::R)) {
            camera.rotation = 0.0f;
            camera.zoom = 1.0f;
        }

        // Zoom with the scroll wheel or trackpad, but not too far in or out.
        camera.zoom += GetScrollY() * 0.05f;
        if (camera.zoom < 0.3f) camera.zoom = 0.3f;
        if (camera.zoom > 4.0f) camera.zoom = 4.0f;

        // offset is where the target appears on the screen: the middle of the window.
        camera.offset = Vector2(GetWidth() / 2.0f, GetHeight() / 2.0f);

        // lerp moves the camera a part of the way to the player every frame,
        // so it follows smoothly instead of being glued to the player.
        camera.target = camera.target.lerp(player, 5.0f * dt);

        // The mouse position is on the screen. ScreenToWorld tells us
        // where that point is in the world, so the marker lands where you clicked.
        if (IsMouseButtonPressed(MouseButton::Left)) {
            markers.push_back(camera.ScreenToWorld(GetMousePos()));
        }

        BeginDraw();

        // Everything between BeginCamera and EndCamera is drawn through the camera.
        BeginCamera(camera);

        // A checkerboard floor, so you can see the camera moving.
        for (float y = 0.0f; y < worldSize; y += tileSize) {
            for (float x = 0.0f; x < worldSize; x += tileSize) {
                bool dark = static_cast<int>((x + y) / tileSize) % 2 == 0;
                DrawRect(Rect(x, y, tileSize, tileSize), dark ? Color(36, 60, 48) : Color(44, 72, 56));
            }
        }
        DrawRectLines(Rect(0.0f, 0.0f, worldSize, worldSize), Color(255, 255, 255), 4);

        for (const Vector2& marker : markers) {
            DrawPolygon(marker, 14.0f, 5, Color(240, 110, 95));
        }
        DrawCircle(player, 20.0f, Color(255, 200, 0));

        EndCamera();

        // Drawn after EndCamera, so this text stays fixed on the screen.
        DrawText("WASD: move   Scroll: zoom   Q / E: rotate   R: reset   Click: place marker", {20.0f, 20.0f}, 16.0f, Color(220, 220, 230));
        DrawText("Zoom: " + std::to_string(camera.zoom).substr(0, 4), {20.0f, 46.0f}, 16.0f, Color(150, 150, 170));
        EndDraw();
    }

    return 0;
}
