#include <MacEngine/MacEngine.h>
#include <string>

using namespace Engine;

// Draw text centered horizontally in the window.
// MeasureText tells us how wide the text will be.
void DrawCentered(const std::string& text, float y, float size, Color color) {
    Vector2 measured = MeasureText(text, size);
    DrawText(text, {(GetWidth() - measured.x) / 2.0f, y}, size, color);
}

int main() {
    Window window = Window(800, 450, "Name input");
    window.SetBackgroundColor(Color(24, 28, 48));

    const int maxLetters = 16;
    std::string name;
    bool done = false;

    // Counts the seconds, used to make the cursor blink.
    float blink = 0.0f;

    while (!window.ShouldClose()) {
        window.PollEvents();
        blink += GetDeltaTime();

        if (!done) {
            // GetTextPressed returns everything typed in this frame, as UTF-8.
            // It follows the keyboard layout, so á, ő and ű work too.
            std::string typed = GetTextPressed();

            // Utf8Length counts letters. name.size() would count bytes, and "á" is 2 bytes.
            if (Utf8Length(name) + Utf8Length(typed) <= maxLetters) name += typed;

            // IsKeyPressedRepeat repeats while the key is held, like in a normal text field.
            // PopUtf8 removes the last letter, even if it is more than one byte.
            if (IsKeyPressedRepeat(Key::Backspace)) PopUtf8(name);

            if (IsKeyPressed(Key::Enter) && !name.empty()) done = true;
        } else if (IsKeyPressed(Key::Escape)) {
            done = false;
        }

        BeginDraw();
        if (!done) {
            DrawCentered("What is your name?", 120.0f, 32.0f, Color(230, 230, 240));

            // The text box: a filled rectangle with an outline.
            Rect box = Rect((GetWidth() - 440.0f) / 2.0f, 190.0f, 440.0f, 64.0f);
            DrawRect(box, Color(14, 16, 30));
            DrawRectLines(box, Color(91, 116, 255), 2);

            // Show a "_" cursor for half a second, then hide it for half a second.
            std::string shown = name;
            if (static_cast<int>(blink * 2.0f) % 2 == 0) shown += "_";
            DrawText(shown, {box.left() + 18.0f, box.top() + 18.0f}, 28.0f, Color(255, 255, 255));

            DrawCentered(std::to_string(Utf8Length(name)) + " / " + std::to_string(maxLetters), 270.0f, 16.0f, Color(120, 125, 150));
            DrawCentered("Enter: done   Backspace: delete", 380.0f, 16.0f, Color(120, 125, 150));
        } else {
            DrawCentered("Hello, " + name + "!", 180.0f, 40.0f, Color(147, 227, 166));
            DrawCentered("Escape: change name", 380.0f, 16.0f, Color(120, 125, 150));
        }
        EndDraw();
    }

    return 0;
}
