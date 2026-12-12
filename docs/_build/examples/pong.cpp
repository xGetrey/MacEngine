#include <MacEngine/MacEngine.h>
#include <algorithm>
#include <string>

using namespace Engine;

int main() {
    // Create the window. This also starts the renderer, input and timing.
    Window window = Window(960, 640, "Pong");
    window.SetBackgroundColor(Color(170, 35, 180));

    // Speeds are in pixels per second, so we multiply them by the frame time later.
    const float paddleSpeed = 450.0f;
    const float ballSize = 16.0f;
    const Color white = Color(255, 255, 255);

    // A Rect is a position (top-left corner) plus a size. We use it for the paddles.
    Rect left = Rect(30.0f, GetHeight() / 2.0f - 50.0f, 16.0f, 100.0f);
    Rect right = Rect(GetWidth() - 46.0f, GetHeight() / 2.0f - 50.0f, 16.0f, 100.0f);

    // The ball starts in the middle of the window.
    Vector2 ballPos = Vector2(GetWidth() / 2.0f, GetHeight() / 2.0f);
    Vector2 ballSpeed = Vector2(320.0f, 220.0f);

    int leftScore = 0;
    int rightScore = 0;

    // The main loop runs once per frame until the window is closed.
    while (!window.ShouldClose()) {
        // Read keyboard and mouse input for this frame.
        window.PollEvents();

        // Seconds since the last frame. Multiplying by it keeps the speed the same on every display.
        float dt = GetDeltaTime();

        // W and S use the physical key position, so they work on every keyboard layout.
        if (IsPhysicalKeyDown(Key::W)) left.pos.y -= paddleSpeed * dt;
        if (IsPhysicalKeyDown(Key::S)) left.pos.y += paddleSpeed * dt;
        if (IsKeyDown(Key::Up)) right.pos.y -= paddleSpeed * dt;
        if (IsKeyDown(Key::Down)) right.pos.y += paddleSpeed * dt;

        // Keep the paddles inside the window.
        left.pos.y = std::clamp(left.pos.y, 0.0f, GetHeight() - left.height);
        right.pos.y = std::clamp(right.pos.y, 0.0f, GetHeight() - right.height);

        // Move the ball, then build a Rect around it for collision checks.
        ballPos += ballSpeed * dt;
        Rect ball = Rect(ballPos.x - ballSize / 2.0f, ballPos.y - ballSize / 2.0f, ballSize, ballSize);

        // Bounce off the top and bottom edges.
        // Checking the direction too stops the ball from getting stuck in the wall.
        if (ball.top() < 0.0f && ballSpeed.y < 0.0f) ballSpeed.y = -ballSpeed.y;
        if (ball.bottom() > GetHeight() && ballSpeed.y > 0.0f) ballSpeed.y = -ballSpeed.y;

        // Bounce off the paddles, and get 5% faster each time.
        if (ball.intersects(left) && ballSpeed.x < 0.0f) ballSpeed.x = -ballSpeed.x * 1.05f;
        if (ball.intersects(right) && ballSpeed.x > 0.0f) ballSpeed.x = -ballSpeed.x * 1.05f;

        // The ball left the window: give a point to the other player and serve again.
        if (ball.right() < 0.0f || ball.left() > GetWidth()) {
            if (ball.right() < 0.0f) rightScore++;
            else leftScore++;

            ballPos = Vector2(GetWidth() / 2.0f, GetHeight() / 2.0f);
            ballSpeed = Vector2(ballSpeed.x > 0.0f ? -320.0f : 320.0f, 220.0f);
        }

        // Everything is drawn between BeginDraw and EndDraw. Later calls are drawn on top.
        BeginDraw();
        DrawLine({GetWidth() / 2.0f, 0.0f}, {GetWidth() / 2.0f, static_cast<float>(GetHeight())}, Color(255, 255, 255, 90), 2);
        DrawText(std::to_string(leftScore), {GetWidth() / 2.0f - 70.0f, 30.0f}, 40.0f, white);
        DrawText(std::to_string(rightScore), {GetWidth() / 2.0f + 40.0f, 30.0f}, 40.0f, white);
        DrawRect(left, white);
        DrawRect(right, white);
        DrawCircle(ballPos, ballSize / 2.0f, Color(20, 20, 20));
        EndDraw();
    }

    return 0;
}
