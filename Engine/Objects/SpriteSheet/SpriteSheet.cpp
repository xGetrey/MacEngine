//
//  SpriteSheet.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 07..
//

#include "SpriteSheet.h"
#include "../../Core/Rect/Rect.h"

namespace Engine {
    SpriteSheet::SpriteSheet(Texture texture, int rows, int columns) : texture(texture), rows(rows), columns(columns) { }
    
    float SpriteSheet::cellWidth() const {
        return texture.width / columns;
    }
    
    float SpriteSheet::cellHeight() const {
        return texture.height / rows;
    }
    
    Rect SpriteSheet::getCell(int row, int column) const {
        return Rect(cellWidth() * column, cellHeight() * row, cellWidth(), cellHeight());
    }
}
