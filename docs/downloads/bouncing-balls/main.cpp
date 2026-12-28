#include <MacEngine/MacEngine.h>
#include <cstdlib>
#include <ctime>
#include <string>
#include <vector>

using namespace Engine;

// Everything we need to know about one ball.
struct Ball {
    Vector2 pos;
    Vector2 speed;
    float radius;
    Color color;
};

// A random number between min and max.
float RandomRange(float min, float max) {
    return min + (max - min) * (std::rand() / static_cast<float>(RAND_MAX));
}

int main() {
    // Seed the random numbers with the current time, so every run is different.
    std::srand(static_cast<unsigned>(std::time(nullptr)));

    Window window = Window(900, 600, "Bouncing balls");
    window.SetBackgroundColor(Color(20, 24, 40));

    // Load the sound once, before the loop. This is a sound that comes with macOS,
    // so you don't have to download anything.
    Sound pop = LoadSound("/System/Library/Sounds/Pop.aiff");
    SetSoundVolume(pop, 0.4f);

    // All balls live in a vector, so we can add as many as we like.
    std::vector<Ball> balls;

    // Gravity pulls the balls down by this many pixels per second, every second.
    const float gravity = 900.0f;

    while (!window.ShouldClose()) {
        window.PollEvents();
        float dt = GetDeltaTime();

        // Left click: make a new ball at the mouse with a random speed, size and color.
        if (IsMouseButtonPressed(MouseButton::Left)) {
            Ball ball;
            ball.pos = GetMousePos();
            ball.speed = Vector2(RandomRange(-300.0f, 300.0f), RandomRange(-500.0f, -100.0f));
            ball.radius = RandomRange(10.0f, 30.0f);
            ball.color = Color(static_cast<uint8_t>(RandomRange(80, 255)), static_cast<uint8_t>(RandomRange(80, 255)), static_cast<uint8_t>(RandomRange(80, 255)));
            balls.push_back(ball);
        }

        // Right click: remove every ball.
        if (IsMouseButtonPressed(MouseButton::Right)) balls.clear();

        // Update every ball. The & means we change the ball in the vector, not a copy.
        for (Ball& ball : balls) {
            // Gravity changes the speed, the speed changes the position.
            ball.speed.y += gravity * dt;
            ball.pos += ball.speed * dt;

            // Bounce off the left and right walls.
            if (ball.pos.x < ball.radius && ball.speed.x < 0.0f) ball.speed.x = -ball.speed.x;
            if (ball.pos.x > GetWidth() - ball.radius && ball.speed.x > 0.0f) ball.speed.x = -ball.speed.x;

            // Bounce off the floor. Each bounce keeps 80% of the speed, so the balls slowly stop.
            if (ball.pos.y > GetHeight() - ball.radius && ball.speed.y > 0.0f) {
                ball.pos.y = GetHeight() - ball.radius;

                // Only play the sound for real bounces, not when the ball is almost resting.
                if (ball.speed.y > 150.0f) PlaySound(pop);

                ball.speed.y = -ball.speed.y * 0.8f;
                ball.speed.x *= 0.98f;
            }
        }

        BeginDraw();
        for (const Ball& ball : balls) {
            DrawCircle(ball.pos, ball.radius, ball.color);
        }
        DrawText("Left click: new ball   Right click: clear", {20.0f, 20.0f}, 18.0f, Color(200, 200, 220));
        DrawText("Balls: " + std::to_string(balls.size()), {20.0f, 48.0f}, 18.0f, Color(140, 140, 170));
        EndDraw();
    }

    // Free the sound when the program ends.
    UnloadSound(pop);
    return 0;
}
