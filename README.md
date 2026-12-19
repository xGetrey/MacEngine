# MacEngine

A small 2D game framework for macOS, written in C++ and rendered with Metal.

![Pong made with MacEngine](docs/pong.gif)

> **Status:** 0.3, early release. macOS only. The API may still change.

## Features

- Window management (resizable, title, custom icon)
- 2D shapes: rectangles, circles, lines, polygons
- Textures: load PNG/JPG, draw with rotation, scale, flipping and source rects
- Sprites with size, rotation, origin, tint, flipping, `lookAt` and bounds
- Sprite sheets and animated sprites with named clips, speed, looping and playback control
- Text rendering with a built-in bitmap font (UTF-8, accented letters)
- 2D camera with zoom and rotation
- Keyboard input by key label (`IsKeyDown`) or physical position (`IsPhysicalKeyDown`)
- Mouse input: buttons, position, delta, scroll
- Text input (`GetCharPressed`, `GetTextPressed`) with UTF-8 helpers (`AppendUtf8`, `PopUtf8`, `Utf8Length`)
- Sound effects: load WAV/MP3/AIFF/M4A, play, pause, resume, stop, volume
- Native macOS menu bar
- Delta time, FPS counter, target FPS
- MSAA antialiasing

## Not yet

- Audio streaming (sounds are fully loaded into memory)
- Gamepad support
- Windows / Linux (planned)

## Requirements

- macOS 13 or newer (Apple Silicon or Intel)
- Xcode Command Line Tools (`xcode-select --install`)
- CMake 3.20 or newer
- A C++20 compiler (Apple Clang)

## Installation

### Option 1: Installer (easiest)

1. Download `MacEngine-0.3.0.pkg` from the [latest release](https://github.com/xGetrey/MacEngine/releases/latest).
2. Double-click it and follow the steps.

The installer is not signed yet, so macOS may block it the first time. If you see a message that it "can't be opened":

1. Open **System Settings → Privacy & Security**.
2. Scroll down and click **Open Anyway** next to the MacEngine message.
3. Double-click the installer again.

### Option 2: ZIP

Download `MacEngine-0.3.0.zip` from the [latest release](https://github.com/xGetrey/MacEngine/releases/latest). It contains the `include` and `lib` folders. Copy them wherever you like and point CMake to that folder with `-DCMAKE_PREFIX_PATH=/path/to/MacEngine-0.3.0`.

### Option 3: Build from source

```sh
git clone https://github.com/xGetrey/MacEngine.git
cd MacEngine
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
sudo cmake --install build
```

Options 1 and 3 install MacEngine to `/usr/local`:

| Path | Content |
| --- | --- |
| `/usr/local/lib/libMacEngine.a` | The library |
| `/usr/local/include/MacEngine/` | Header files |
| `/usr/local/lib/cmake/MacEngine/` | Files for CMake `find_package` |

## Usage

`CMakeLists.txt`:

```cmake
cmake_minimum_required(VERSION 3.20)
project(MyGame)

set(CMAKE_CXX_STANDARD 20)

find_package(MacEngine REQUIRED)

add_executable(MyGame main.cpp)
target_link_libraries(MyGame PRIVATE MacEngine::MacEngine)
```

`main.cpp`:

```cpp
#include <MacEngine/MacEngine.h>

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
```

Build and run it:

```sh
cmake -S . -B build
cmake --build build
./build/MyGame
```

## Sprites

![Sprites, sprite sheets and animated sprites in MacEngine 0.3](docs/sprites.gif)

A `Sprite` stores how an image looks: texture, size, rotation, origin, tint and flipping. It does not store a position, you pass it to `draw()`. This way one sprite can be drawn in many places.

```cpp
Texture treeTexture = LoadTexture("tree.png");

Sprite tree = Sprite(treeTexture);
tree.setScale(2.0f);
tree.tint = Color(255, 120, 120);
tree.flipX = true;
tree.angle = 45.0f;

tree.draw({400.0f, 300.0f});
```

| Member | Meaning |
| --- | --- |
| `width`, `height` | Drawn size in pixels. Defaults to the image size. |
| `angle` | Rotation in degrees |
| `origin` | Pivot point from `0` to `1`. Default `(0.5, 0.5)` is the center, so the position passed to `draw()` is the center of the sprite. |
| `tint` | Color multiplier. Default is white (no change). |
| `flipX`, `flipY` | Mirror the image |

| Method | Meaning |
| --- | --- |
| `draw(position)` | Draw the sprite |
| `setScale(scale)` | Set the size to the original size times `scale` |
| `resetSize()` | Set the size back to the original size |
| `lookAt(position, target, offset)` | Rotate toward `target`. `offset` is in degrees and is useful if the image does not face right (e.g. `90` for an image facing up). |
| `getBounds(position)` | Axis-aligned `Rect` around the sprite, rotation included |

`draw()` is `virtual`, so you can make your own sprite type by inheriting from `Sprite`.

A sprite does not own its texture. Many sprites can share one texture, so call `UnloadTexture` yourself when you no longer need it.

### Sprite sheets

A `SpriteSheet` splits an image into a grid of equal cells. It is created with the number of rows and columns:

```cpp
Texture playerTexture = LoadTexture("player.png");
SpriteSheet sheet = SpriteSheet(playerTexture, 8, 5);

Sprite icon = Sprite(sheet, 2, 0);
```

`Sprite(sheet, row, column)` makes a sprite from a single cell.

### Animated sprites

An `AnimatedSprite` is a `Sprite` that plays clips from a sprite sheet. A clip is one row of the sheet:

```cpp
AnimatedSprite player = AnimatedSprite(sheet);
player.addClip("idle", 0, 5, 5.0f);
player.addClip("run", 2, 5, 10.0f);
player.addClip("die", 6, 5, 8.0f, false);
player.setScale(2.0f);

while (!window.ShouldClose()) {
    window.PollEvents();

    if (IsPhysicalKeyDown(Key::D)) player.play("run");
    else player.play("idle");

    player.update();

    BeginDraw();
    player.draw({400.0f, 300.0f});
    EndDraw();
}
```

`addClip(name, row, frameCount, fps, loop = true)` adds a clip. Call `update()` once per frame to advance the animation.

`play(name)` can be called every frame: if the clip is already playing, it keeps going instead of restarting. A clip that has finished (not looping) restarts when you play it again.

| Member / method | Meaning |
| --- | --- |
| `play(name)` | Start a clip |
| `stop()` | Stop and go back to the first frame |
| `pause()`, `resume()` | Pause and continue where it stopped |
| `isPlaying()` | Whether the animation is running |
| `isFinished()` | Whether a non-looping clip reached its last frame |
| `setFrame(frame)` | Jump to a frame of the current clip |
| `speed` | Speed multiplier. `2` is twice as fast, `0.5` is half speed. |
| `loopCount` | How many times a looping clip has played since `play()` |

Everything from `Sprite` works on animated sprites too (`tint`, `flipX`, `angle`, `lookAt`, ...).

## Uninstall

```sh
sudo rm -rf /usr/local/include/MacEngine /usr/local/lib/cmake/MacEngine /usr/local/lib/libMacEngine.a
sudo pkgutil --forget io.github.xgetrey.macengine.MacEngine
```

The second line is only needed if you used the installer.

## Roadmap

Plans may change during development, and new features may be added.

- **0.1**: window, shapes, textures, text, camera, keyboard and mouse input
- **0.2**: sound effects, text input
- **0.3**: sprites, sprite sheets and animated sprites
- **0.4** (planned): Windows support with an OpenGL renderer. The name stays MacEngine.
- **Later**: gamepad support, texture filter choice (nearest / linear), tilemaps, a debug view for loaded textures, sounds and sprites, maybe Linux support and audio streaming

## Feedback

Found a bug or have an idea? Please open an [issue](https://github.com/xGetrey/MacEngine/issues).

## Credits

- Built-in font: [font8x8](https://github.com/dhepper/font8x8) by Daniel Hepper (public domain)
- Image loading: [stb_image](https://github.com/nothings/stb) by Sean Barrett (public domain / MIT)

## License

MacEngine is licensed under the [zlib License](LICENSE).
