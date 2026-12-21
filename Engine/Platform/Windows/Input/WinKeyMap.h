//
//  WinKeyMap.h
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 21..
//

#pragma once

#include "../../../Core/Input/KeyCodes.h"

namespace Engine {
	Key TranslateKey(unsigned int code);
	Key TranslateLogical(unsigned int virtualKey, unsigned int code);
	Key LogicalKeyDown(unsigned int virtualKey, unsigned int code);
	Key LogicalKeyUp(unsigned int virtualKey, unsigned int code);
	void ClearPressedKeys();
}
