#include <MacEngine/MacEngine.h>

using namespace Engine;

int main() {
    Window window = Window(900, 600, "Animated character");
    window.SetBackgroundColor(Color(40, 44, 60));

    // player.png must be in the folder you start the program from.
    // The image is a grid of 3 rows and 6 columns, each cell is one frame (32 x 32 pixels):
    //   row 0: idle (4 frames)
    //   row 1: run (6 frames)
    //   row 2: attack (5 frames)
    Texture playerTexture = LoadTexture("player.png");
    SpriteSheet sheet = SpriteSheet(playerTexture, 3, 6);

    // An AnimatedSprite plays clips from the sheet. A clip is one row.
    // addClip(name, row, frame count, frames per second, loop)
    AnimatedSprite player = AnimatedSprite(sheet);
    player.addClip("idle", 0, 4, 6.0f);
    player.addClip("run", 1, 6, 12.0f);
    player.addClip("attack", 2, 5, 14.0f, false);

    // The frames are tiny pixel art, so we draw them 4 times bigger.
    player.setScale(4.0f);

    // The sprite does not store its position, we keep it here and pass it to draw().
    Vector2 pos = Vector2(GetWidth() / 2.0f, GetHeight() / 2.0f);
    const float walkSpeed = 220.0f;
    bool attacking = false;

    while (!window.ShouldClose()) {
        window.PollEvents();
        float dt = GetDeltaTime();

        // Holding Shift makes the character run: it moves faster
        // and the animation plays faster too (speed is a multiplier).
        bool running = IsKeyDown(Key::LeftShift);
        player.speed = running ? 1.6f : 1.0f;
        float speed = running ? walkSpeed * 1.6f : walkSpeed;

        // Start an attack. It plays once, see below.
        if (IsKeyPressed(Key::Space)) attacking = true;

        // The character can't move while attacking.
        bool moving = false;
        if (!attacking) {
            if (IsPhysicalKeyDown(Key::A)) {
                pos.x -= speed * dt;
                // The image faces right, so mirror it when walking left.
                player.flipX = true;
                moving = true;
            }
            if (IsPhysicalKeyDown(Key::D)) {
                pos.x += speed * dt;
                player.flipX = false;
                moving = true;
            }
        }

        // Pick the clip for this frame. play() can be called every frame:
        // if the clip is already playing, it keeps going instead of restarting.
        if (attacking) {
            player.play("attack");
            // "attack" does not loop, so it finishes after its last frame.
            if (player.isFinished()) attacking = false;
        } else if (moving) {
            player.play("run");
        } else {
            player.play("idle");
        }

        // Move the animation forward. Call this once per frame.
        player.update();

        BeginDraw();
        // A simple floor line under the character's feet.
        DrawRect(Rect(0.0f, pos.y + player.height / 2.0f - 8.0f, static_cast<float>(GetWidth()), 4.0f), Color(90, 100, 130));
        // The position is the center of the sprite, because the default origin is (0.5, 0.5).
        player.draw(pos);
        DrawText("A / D: walk   Shift: run   Space: attack", {20.0f, 20.0f}, 18.0f, Color(220, 220, 230));
        EndDraw();
    }

    // Sprites don't own their texture, so we free it ourselves.
    UnloadTexture(playerTexture);
    return 0;
}
