//
//  Image.h
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 19..
//

#pragma once

#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

namespace Engine {

namespace Internal {

struct Image {
    int width = 0;
    int height = 0;
    std::vector<uint8_t> rgba;
};

bool Image_LoadFromFile(const std::string& path, Image& image);
bool Image_LoadFromMemory(const uint8_t* data, size_t size, Image& image);
bool Image_Resize(const Image& source, int width, int height, Image& result);

}

}
