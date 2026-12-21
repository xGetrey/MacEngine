//
//  WinKeyMap.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 21..
//

#include <iostream>
#include "WinKeyMap.h"

namespace {

	Engine::Key s_PressedKeys[512] = {};

}

namespace Engine {
	Key TranslateKey(unsigned int code) {
		switch (code) {
			case 0x1E: return Key::A;
			case 0x30: return Key::B;
			case 0x2E: return Key::C;
			case 0x20: return Key::D;
			case 0x12: return Key::E;
			case 0x21: return Key::F;
			case 0x22: return Key::G;
			case 0x23: return Key::H;
			case 0x17: return Key::I;
			case 0x24: return Key::J;
			case 0x25: return Key::K;
			case 0x26: return Key::L;
			case 0x32: return Key::M;
			case 0x31: return Key::N;
			case 0x18: return Key::O;
			case 0x19: return Key::P;
			case 0x10: return Key::Q;
			case 0x13: return Key::R;
			case 0x1F: return Key::S;
			case 0x14: return Key::T;
			case 0x16: return Key::U;
			case 0x2F: return Key::V;
			case 0x11: return Key::W;
			case 0x2D: return Key::X;
			case 0x15: return Key::Y;
			case 0x2C: return Key::Z;

			case 0x3B: return Key::F1;
			case 0x3C: return Key::F2;
			case 0x3D: return Key::F3;
			case 0x3E: return Key::F4;
			case 0x3F: return Key::F5;
			case 0x40: return Key::F6;
			case 0x41: return Key::F7;
			case 0x42: return Key::F8;
			case 0x43: return Key::F9;
			case 0x44: return Key::F10;
			case 0x57: return Key::F11;
			case 0x58: return Key::F12;

			case 0x02: return Key::Num1;
			case 0x03: return Key::Num2;
			case 0x04: return Key::Num3;
			case 0x05: return Key::Num4;
			case 0x06: return Key::Num5;
			case 0x07: return Key::Num6;
			case 0x08: return Key::Num7;
			case 0x09: return Key::Num8;
			case 0x0A: return Key::Num9;
			case 0x0B: return Key::Num0;

			case 0x14D: return Key::Right;
			case 0x14B: return Key::Left;
			case 0x150: return Key::Down;
			case 0x148: return Key::Up;

			case 0x01: return Key::Escape;
			case 0x0F: return Key::Tab;
			case 0x39: return Key::Space;
			case 0x0E: return Key::Backspace;
			case 0x1C: return Key::Enter;

			case 0x2A: return Key::LeftShift;
			case 0x36: return Key::RightShift;
			case 0x1D: return Key::LeftControl;
			case 0x11D: return Key::RightControl;
			case 0x38: return Key::LeftAlt;
			case 0x138: return Key::AltGr;

			default:
				#ifndef NDEBUG
				std::cout << "Unknown Input" << std::endl;
				#endif
				return Key::Unknown;
		}
	}

	Key TranslateLogical(unsigned int virtualKey, unsigned int code) {
		if (virtualKey >= 'A' && virtualKey <= 'Z') {
			return static_cast<Key>(static_cast<int>(Key::A) + (virtualKey - 'A'));
		}

		if (virtualKey >= '0' && virtualKey <= '9') {
			return static_cast<Key>(static_cast<int>(Key::Num0) + (virtualKey - '0'));
		}

		return TranslateKey(code);
	}

	Key LogicalKeyDown(unsigned int virtualKey, unsigned int code) {
		if (code >= 512) return TranslateLogical(virtualKey, code);

		if (s_PressedKeys[code] != Key::Unknown) return s_PressedKeys[code];

		Key key = TranslateLogical(virtualKey, code);
		s_PressedKeys[code] = key;
		return key;
	}

	Key LogicalKeyUp(unsigned int virtualKey, unsigned int code) {
		if (code >= 512) return TranslateLogical(virtualKey, code);

		Key key = s_PressedKeys[code];
		s_PressedKeys[code] = Key::Unknown;
		return key != Key::Unknown ? key : TranslateLogical(virtualKey, code);
	}

	void ClearPressedKeys() {
		for (int i = 0; i < 512; i++) s_PressedKeys[i] = Key::Unknown;
	}
}
