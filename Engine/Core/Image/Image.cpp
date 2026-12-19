//
//  Image.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 19..
//

#include "Image.h"
#include <algorithm>
#include <climits>

#define STB_IMAGE_STATIC
#define STB_IMAGE_IMPLEMENTATION
#define STBI_WINDOWS_UTF8
#include "../../ThirdParty/stb_image/stb_image.h"

namespace Engine {

namespace Internal {

static bool TakePixels(stbi_uc* pixels, int width, int height, Image& image) {
    if (!pixels) return false;
    image.width = width;
    image.height = height;
    image.rgba.assign(pixels, pixels + static_cast<size_t>(width) * height * 4);
    stbi_image_free(pixels);
    return true;
}

bool Image_LoadFromFile(const std::string& path, Image& image) {
    int width = 0;
    int height = 0;
    int channels = 0;
    stbi_uc* pixels = stbi_load(path.c_str(), &width, &height, &channels, 4);
    return TakePixels(pixels, width, height, image);
}

bool Image_LoadFromMemory(const uint8_t* data, size_t size, Image& image) {
    if (!data || size == 0 || size > INT_MAX) return false;
    int width = 0;
    int height = 0;
    int channels = 0;
    stbi_uc* pixels = stbi_load_from_memory(data, static_cast<int>(size), &width, &height, &channels, 4);
    return TakePixels(pixels, width, height, image);
}

bool Image_Resize(const Image& source, int width, int height, Image& result) {
    if (source.rgba.empty() || width <= 0 || height <= 0) return false;

    std::vector<uint8_t> pixels(static_cast<size_t>(width) * height * 4);

    for (int y = 0; y < height; ++y) {
        int y0 = y * source.height / height;
        int y1 = std::max(y0 + 1, (y + 1) * source.height / height);

        for (int x = 0; x < width; ++x) {
            int x0 = x * source.width / width;
            int x1 = std::max(x0 + 1, (x + 1) * source.width / width);

            double red = 0.0;
            double green = 0.0;
            double blue = 0.0;
            double alpha = 0.0;
            int count = 0;

            for (int sy = y0; sy < y1; ++sy) {
                for (int sx = x0; sx < x1; ++sx) {
                    const uint8_t* p = &source.rgba[(static_cast<size_t>(sy) * source.width + sx) * 4];
                    double a = p[3];
                    red += p[0] * a;
                    green += p[1] * a;
                    blue += p[2] * a;
                    alpha += a;
                    ++count;
                }
            }

            uint8_t* out = &pixels[(static_cast<size_t>(y) * width + x) * 4];
            if (alpha > 0.0) {
                out[0] = static_cast<uint8_t>(red / alpha + 0.5);
                out[1] = static_cast<uint8_t>(green / alpha + 0.5);
                out[2] = static_cast<uint8_t>(blue / alpha + 0.5);
            }
            out[3] = static_cast<uint8_t>(alpha / count + 0.5);
        }
    }

    result.width = width;
    result.height = height;
    result.rgba = std::move(pixels);
    return true;
}

}

}
