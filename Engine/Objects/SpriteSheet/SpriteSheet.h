//
//  SpriteSheet.h
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 07..
//

#pragma once
#include "../../Renderer/Texture/Texture.h"


namespace Engine {

struct SpriteSheet {
    Texture texture;
    int rows;
    int columns;
    
    SpriteSheet(Texture texture, int rows, int columns);
    
    float cellWidth() const;
    float cellHeight() const;
    Rect getCell(int row, int column) const;
};

}
