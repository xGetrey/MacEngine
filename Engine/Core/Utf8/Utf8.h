//
//  Utf8.h
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 11. 29..
//

#pragma once

#include <cstdint>
#include <string>

namespace Engine {

void AppendUtf8(std::string& text, uint32_t codepoint);
void PopUtf8(std::string& text);
int Utf8Length(const std::string& text);

}
