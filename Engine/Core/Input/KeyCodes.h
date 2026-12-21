//
//  KeyCodes.h
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 10. 28..
//

#pragma once

namespace Engine {

enum class Key {
    Unknown = 0,
    A, B, C, D, E, F, G, H, I, J, K, L, M, N, O, P, Q, R, S, T, U, V, W, X, Y, Z,
    Num0, Num1, Num2, Num3, Num4, Num5, Num6, Num7, Num8, Num9,
    Space, Enter, Escape, Tab, Backspace,
    Left, Right, Up, Down,
    LeftShift, RightShift, LeftControl, RightControl,
    LeftOption, RightOption, LeftCommand, RightCommand,
    F1, F2, F3, F4, F5, F6, F7, F8, F9, F10, F11, F12,
    Count,

    LeftAlt = LeftOption,
    RightAlt = RightOption,
    AltGr = RightOption
};

enum class MouseButton { Left, Right, Middle, Count };

}
