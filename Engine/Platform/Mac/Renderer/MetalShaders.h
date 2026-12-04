//
//  MetalShaders.h
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 11. 13..
//

#pragma once

namespace Engine::Internal {

#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wc23-extensions"
inline constexpr char kShaderData[] = {
#embed "Shaders.metal"
    , 0
};
#pragma clang diagnostic pop

inline const char* kShaderSource = kShaderData;

}
