# Extra words the search should understand, mostly in English and Hungarian.
# A result is found when the user types one of these words, even if the
# word itself does not appear on the page. Accents and case don't matter,
# and the search also handles word endings ("pozícióját") and small typos.
#
# SECTION_KEYWORDS: "page#anchor" -> words. Every function described in that
#                   section inherits these words too.
# API_KEYWORDS:     function or type name -> extra words for that entry only.

SECTION_KEYWORDS = {
    # Getting started
    "getting-started#requirements": "requirements require system macos version xcode clang compiler cmake apple silicon intel m1 m2 m3 követelmény rendszer fordító verzió",
    "getting-started#install": "install installation setup download get pkg zip source library telepítés telepít letöltés beszerzés beállítás könyvtár",
    "getting-started#installer": "installer pkg package telepítő csomag",
    "getting-started#zip": "zip manual prefix path cmake_prefix_path kézi útvonal",
    "getting-started#source": "source build compile git clone github forráskód fordítás lefordít",
    "getting-started#first-program": "first program hello world example start begin tutorial cmakelists main cpp build run quickstart első program példa kezdés kezdő bevezető futtatás fordítás",
    "getting-started#how-it-works": "how works structure game loop main loop frame lifecycle basics hogyan működik szerkezet felépítés ciklus játékciklus alapok",
    "getting-started#uninstall": "uninstall remove delete eltávolítás törlés leszedés",

    # Window & app
    "window#create": "window open create main loop game loop app application start run shouldclose pollevents ablak megnyitás létrehozás fő ciklus játékciklus alkalmazás indítás",
    "window#settings": "size width height resize resizable title icon dock background backgroundcolor minimize close button window size screen size méret szélesség magasság átméretezés átméretezhető cím ikon háttér háttérszín bezárás bezár gomb kis méret ablakméret képernyőméret",
    "window#menubar": "menu menubar menu bar shortcut hotkey command item separator macos menu menü menüsor menüpont gyorsbillentyű billentyűparancs parancs elválasztó",
    "window#time": "time delta deltatime dt fps frame rate framerate frames per second speed smooth timer clock limit vsync 60 120 idő delta képkocka képkockasebesség sebesség időzítő óra korlát gyorsaság lassú gyors",
    "window#screen": "screen display monitor resolution retina scale factor hz refresh rate hdr dock menu bar visible displaymetrics képernyő kijelző monitor felbontás retina méretarány frissítés hdr látható terület",
    "window#antialiasing": "antialiasing anti aliasing msaa smooth edges jagged quality samples élsimítás simítás minőség recés szélek minta",

    # Drawing
    "drawing#frame": "draw drawing render rendering frame begin end begindraw enddraw screen clear order layer rajzolás rajzol kirajzolás renderelés képkocka képernyő sorrend réteg",
    "drawing#colors": "color colour colors rgb rgba red green blue alpha transparent transparency opacity see through tint szín színek piros zöld kék átlátszó átlátszóság áttetsző",
    "drawing#shapes": "shape shapes rectangle rect circle ball line polygon triangle hexagon square box dot point outline border thickness alakzat alakzatok téglalap kör labda vonal sokszög háromszög hatszög négyzet doboz pont körvonal keret vastagság",
    "drawing#textures": "texture textures image images picture png jpg jpeg photo bitmap load graphics asset file background unload textúra textúrák kép képek fénykép betöltés grafika fájl háttérkép felszabadítás",
    "drawing#texture-pro": "texturepro drawtexturepro source dest destination origin pivot center rotate rotation part of image crop flip mirror stretch forrás cél középpont forgáspont forgatás képrész kivágás tükrözés nyújtás",
    "drawing#text": "text font write writing string label score letters print typography size measure center accent utf8 szöveg betű betűk betűtípus írás kiírás felirat pontszám méret középre ékezet",

    # Sprites
    "sprites#sprite": "sprite sprites character player hero enemy object image rotate rotation angle flip mirror scale size tint origin pivot center bounds karakter játékos hős ellenség figura objektum forgatás forgat szög tükrözés tükröz nagyítás méretezés középpont határ",
    "sprites#look-at": "aim look at lookat rotate towards face mouse turret gun point direction célzás céloz néz forgat felé egér torony fegyver irány",
    "sprites#custom": "inherit inheritance custom class subclass virtual override derived shadow own type öröklés örököl saját osztály felülírás árnyék típus",
    "sprites#sprite-sheet": "spritesheet sprite sheet atlas tiles tileset grid frames cells rows columns cut slice rács cella cellák sor oszlop képkockák felosztás",
    "sprites#animated-sprite": "animation animations animate animated frames frame clip clips walk walking run running idle jump play loop looping speed fps pause stop animáció animációk animálás animált képkocka klip séta sétál futás fut állás ugrás lejátszás ismétlés sebesség szünet",
    "sprites#one-shot": "attack once one shot single finished end non looping play once hit támadás egyszer egyszeri vége befejeződik ütés",

    # Input
    "input#keyboard": "key keys keyboard press pressed down held hold release released wasd arrow arrows controls control input button move movement layout qwerty qwertz billentyű billentyűk billentyűzet gomb lenyom lenyomva nyomva tart felenged irányítás bemenet mozgás kiosztás",
    "input#keys": "key list keycodes key codes enum letters numbers digits arrows space spacebar enter return escape esc tab backspace shift control ctrl option alt command cmd function keys f1 f12 billentyűlista betűk számok nyilak szóköz",
    "input#mouse": "mouse click clicks clicking cursor pointer button left right middle scroll wheel trackpad touchpad drag delta egér egérgomb gomb kattintás kattint kurzor mutató bal jobb középső görgetés görgő érintőpad húzás",
    "input#text-input": "text input typing type name chat textbox text field input field form utf8 unicode accent accented backspace enter keyboard layout szövegbevitel szöveg gépelés gépel név beírás szövegmező ékezet ékezetes űrlap",

    # Sound
    "sound#basics": "sound sounds audio play playing sfx effect effects wav mp3 aiff m4a noise overlap hang hangok hangeffekt lejátszás lejátsz zaj effekt",
    "sound#functions": "volume stop pause resume loud quiet mute length unload hangerő leállítás leállít szünet szüneteltetés folytatás halk hangos némítás hossz",
    "sound#music": "music background music loop song soundtrack streaming bgm zene háttérzene ismétlés dal",

    # Camera
    "camera#basics": "camera cam view viewport follow following zoom scroll scrolling world level map rotate target offset kamera nézet követés követ nagyítás kicsinyítés görgetés világ pálya térkép forgatás",
    "camera#converting": "screen world coordinates convert conversion mouse world click screentoworld worldtoscreen képernyő világ koordináta koordináták átváltás átalakítás",

    # Math
    "math#vector2": "vector vectors vector2 vec2 position pos coordinate coordinates point location place x y direction velocity speed move movement distance length magnitude normalize normal angle dot product cross product lerp interpolate math vektor vektorok pozíció pozíciók hely helyzet koordináta pont irány sebesség mozgás mozgatás mozog távolság hossz szög szorzat matek matematika",
    "math#vector2-operators": "operator operators plus minus multiply divide add subtract negative opposite művelet műveleti jel összeadás kivonás szorzás osztás ellentett",
    "math#vector2-methods": "length distance squared normalize normalized dot cross lerp rotate rotated angle degrees perpendicular negate equal compare copy tostring hossz távolság négyzet normalizálás skaláris vektoriális forgatás szög fok merőleges összehasonlítás másolás",
    "math#rect": "rect rectangle box collision collide collisions hit hitbox overlap overlapping intersect intersects bounds area contains inside aabb téglalap doboz ütközés ütközik ütközésvizsgálat találat átfedés terület határ benne belül kollision überschneidung colisión collisione kolizja kolizje zderzenie",

    # API list and FAQ
    "api#all": "api reference list all functions types methods index cheat sheet lista összes függvény típus metódus referencia",
    "faq#blocked": "blocked cannot open can't be opened security gatekeeper unsigned privacy open anyway letilt letiltva nem nyitható biztonság aláíratlan",
    "faq#find-package": "cmake error find_package could not find package config prefix not found hiba nem található",
    "faq#xcode": "xcode clion ide editor vscode visual studio code project generator szerkesztő projekt",
    "faq#update": "update upgrade new version newer frissítés frissít új verzió",
    "faq#not-loading": "not loading load missing file not found path relative working directory texture image picture sound black empty nothing shows nem töltődik betölt betöltés hiányzik fájl útvonal relatív mappa nem jelenik meg kép képek textúra hang üres fekete",
    "faq#speed": "fast slow speed different mac framerate delta time 120hz 60hz gyors lassú sebesség",
    "faq#pixelated": "pixelated blurry blocky filter nearest linear smooth scaling pixel art pixeles homályos kockás szűrés",
    "faq#characters": "characters letters wrong question mark emoji cyrillic font unicode missing glyph karakter betű rossz kérdőjel hiányzik",
    "faq#windows": "windows linux platform pc cross platform port support windows support platformok",
    "faq#gamepad": "gamepad controller joystick xbox playstation kontroller játékvezérlő",
    "faq#license": "license licence free commercial sell open source zlib licenc ingyenes kereskedelmi eladás nyílt forráskód",
    "faq#bug": "bug report issue problem crash idea feature request hiba hibajelentés probléma összeomlás ötlet",

    # Examples
    "examples#pong": "pong game ball paddle paddles tennis score two player multiplayer játék labda ütő pontszám kétszemélyes",
    "examples#bouncing-balls": "physics gravity bounce bouncing balls random spawn click sound fizika gravitáció pattog pattogás labdák véletlen",
    "examples#character": "platformer character player animation walk run attack sword sprite sheet asset download png karakter játékos animáció séta futás támadás kard letöltés",
    "examples#camera": "map world explore exploration camera follow zoom rotate marker térkép világ bejárás felfedezés kamera követés jelölő",
    "examples#name-input": "name text input box form menu typing keyboard utf8 enter név szöveg szövegmező gépelés beírás",
}

API_KEYWORDS = {
    "Window": "window create open ablak létrehoz",
    "SetBackgroundColor": "background color háttér szín háttérszín",
    "SetIcon": "icon dock ikon",
    "GetWidth": "width size screen szélesség méret",
    "GetHeight": "height size screen magasság méret",
    "GetDeltaTime": "delta dt frame time speed movement idő sebesség mozgás",
    "SetTargetFps": "fps limit frame rate 60 korlát",
    "DrawFPS": "fps counter show számláló",
    "SetAntialiasing": "msaa smooth simítás",
    "Color": "color rgb rgba szín",
    "DrawRect": "rectangle box square fill téglalap doboz négyzet kitöltött",
    "DrawRectLines": "outline border frame körvonal keret",
    "DrawCircle": "circle ball dot round kör labda pont",
    "DrawSemicircle": "half circle semicircle félkör",
    "DrawLine": "line vonal",
    "DrawRoundedLine": "rounded line lekerekített vonal",
    "DrawPolygon": "polygon triangle hexagon pentagon star sokszög háromszög hatszög ötszög",
    "LoadTexture": "load image png jpg picture kép betöltés",
    "LoadTextureFromPixels": "pixels rgba bytes generate pixel bájt generál",
    "UnloadTexture": "free unload release felszabadít",
    "DrawTexture": "draw image picture kép rajzol",
    "DrawTextureEx": "rotate scale image forgat nagyít kép",
    "DrawTexturePro": "source rect part flip region rész tükröz",
    "DrawText": "text write print score label szöveg kiír felirat pontszám",
    "MeasureText": "measure width size center text méret szélesség középre",
    "DrawTextEx": "font spacing betűköz",
    "lookAt": "aim face rotate towards mouse céloz néz forgat",
    "setScale": "scale size bigger smaller zoom méret nagyobb kisebb",
    "getBounds": "bounds collision hitbox rect határ ütközés",
    "flipX": "flip mirror tükröz",
    "addClip": "clip animation add klip animáció hozzáad",
    "play": "play start animation lejátsz indít",
    "isFinished": "finished done end vége kész",
    "IsKeyDown": "key held hold down billentyű nyomva",
    "IsKeyPressed": "key press once tap billentyű lenyom egyszer",
    "IsKeyReleased": "key release up felenged",
    "IsPhysicalKeyDown": "wasd movement layout mozgás kiosztás",
    "IsKeyPressedRepeat": "repeat hold backspace ismétlés",
    "IsMouseButtonDown": "mouse click held egér kattint nyomva",
    "IsMouseButtonPressed": "mouse click egér kattintás",
    "GetMousePos": "mouse position cursor pointer egér pozíció kurzor hely",
    "GetScrollY": "scroll wheel zoom görgetés görgő",
    "GetTextPressed": "typing text input string gépelés szöveg",
    "GetCharPressed": "character char codepoint karakter",
    "PopUtf8": "backspace delete last letter töröl utolsó betű",
    "Utf8Length": "length count letters characters hossz betűk száma",
    "LoadSound": "load sound audio file hang betöltés",
    "PlaySound": "play sound sfx lejátszás hang",
    "StopSound": "stop sound leállít",
    "SetSoundVolume": "volume loud quiet hangerő",
    "IsSoundPlaying": "playing check music zene szól",
    "Camera2D": "camera zoom follow kamera nagyítás követés",
    "BeginCamera": "camera start kamera",
    "ScreenToWorld": "mouse world click convert egér világ átvált",
    "Vector2": "vector position point coordinate vektor pozíció pont koordináta",
    "length": "length magnitude size hossz nagyság",
    "distance": "distance between far close távolság messze közel",
    "normalized": "normalize direction unit irány egység",
    "normalize": "normalize direction unit irány egység",
    "dot": "dot product skaláris szorzat",
    "lerp": "lerp interpolate smooth follow between simít közötte",
    "rotate": "rotate turn forgat",
    "rotated": "rotate turn forgat",
    "angle": "angle direction szög irány",
    "Rect": "rectangle box hitbox téglalap doboz",
    "intersects": "collision collide overlap hit ütközés ütközik átfedés kollision überschneidung colisión collisione kolizja kolizje zderzenie",
    "contains": "inside point click hover benne pont",
    "center": "center middle közép",
}

# PAGE_KEYWORDS: page -> words that name the page's topic itself.
# A page is shown first ("Topics") when the search matches its title or one
# of these words. Words for single sections go in SECTION_KEYWORDS above.
PAGE_KEYWORDS = {
    "docs": "docs documentation manual guide reference dokumentáció leírás útmutató",
    "getting-started": "getting started start begin beginner install installation setup first tutorial első lépések kezdés kezdő telepítés bevezető",
    "window": "window app application main loop menu ablak alkalmazás fő ciklus menü",
    "drawing": "draw drawing render graphics shapes textures text rajzolás rajzol grafika alakzatok textúrák",
    "sprites": "sprite sprites spritesheet sprite sheet animation animated character sprite-ok animáció karakter",
    "input": "input keyboard key keys mouse controls bemenet billentyűzet billentyű egér irányítás",
    "sound": "sound sounds audio music sfx hang hangok zene hangeffekt",
    "camera": "camera 2d camera view zoom follow kamera nézet nagyítás követés",
    "math": "math vector vector2 rect position collision matek vektor pozíció ütközés kollision überschneidung colisión collisione kolizja kolizje zderzenie",
    "api": "api reference function functions list all függvény függvények lista referencia",
    "faq": "faq questions problems help errors gyik kérdések problémák segítség hibák",
    "examples": "examples example sample demo games példák példa minta demó játékok",
    "changelog": "changelog changes release releases version news what's new újdonságok változások kiadás verzió",
}
