//
//  NullDisplayMetrics.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 16..
//

#include "../../../Core/Display/DisplayMetrics.h"

namespace Engine::Detail {

int DisplayMetricsImpl::GetWidth() {
    return 0;
}

int DisplayMetricsImpl::GetHeight() {
    return 0;
}

int DisplayMetricsImpl::GetVisibleWidth() {
    return 0;
}

int DisplayMetricsImpl::GetVisibleHeight() {
    return 0;
}

float DisplayMetricsImpl::GetScaleFactor() {
    return 1.0f;
}

std::string DisplayMetricsImpl::GetDisplayID() {
    return "";
}

float DisplayMetricsImpl::GetDisplayHz() {
    return 60.0f;
}

bool DisplayMetricsImpl::isHDRSupported() {
    return false;
}

}
