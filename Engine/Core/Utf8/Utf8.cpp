//
//  Utf8.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 11. 29..
//

#include "Utf8.h"

namespace {

bool IsContinuationByte(unsigned char byte) {
    return (byte & 0xC0) == 0x80;
}

}

namespace Engine {

void AppendUtf8(std::string& text, uint32_t codepoint) {
    if (codepoint < 0x80) {
        text += static_cast<char>(codepoint);
    } else if (codepoint < 0x800) {
        text += static_cast<char>(0xC0 | (codepoint >> 6));
        text += static_cast<char>(0x80 | (codepoint & 0x3F));
    } else if (codepoint < 0x10000) {
        text += static_cast<char>(0xE0 | (codepoint >> 12));
        text += static_cast<char>(0x80 | ((codepoint >> 6) & 0x3F));
        text += static_cast<char>(0x80 | (codepoint & 0x3F));
    } else {
        text += static_cast<char>(0xF0 | (codepoint >> 18));
        text += static_cast<char>(0x80 | ((codepoint >> 12) & 0x3F));
        text += static_cast<char>(0x80 | ((codepoint >> 6) & 0x3F));
        text += static_cast<char>(0x80 | (codepoint & 0x3F));
    }
}

void PopUtf8(std::string& text) {
    while (!text.empty()) {
        unsigned char last = static_cast<unsigned char>(text.back());
        text.pop_back();
        if (!IsContinuationByte(last)) break;
    }
}

int Utf8Length(const std::string& text) {
    int length = 0;
    for (char c : text) {
        if (!IsContinuationByte(static_cast<unsigned char>(c))) length++;
    }
    return length;
}

}
