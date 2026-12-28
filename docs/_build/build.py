import html
import os
import re
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/xGetrey/MacEngine"
RELEASE = REPO + "/releases/latest"
ISSUES = REPO + "/issues"
VERSION = "0.3.0"
# The site's own domain (bought at Spaceship). GitHub Pages reads it from the CNAME file.
DOMAIN = "macengine.dev"
SITE_URL = f"https://{DOMAIN}/"
VERSIONS = [("0.3", "")]

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i18n
from i18n import LANGS, LANG_NAMES, LOCALES, make_T, tr
i18n.VERSION = VERSION

# ---------------------------------------------------------------- highlighting

CPP_KW = set("""
alignas alignof auto bool break case catch char class const constexpr continue default delete do double
else enum explicit extern false float for friend if inline int long namespace new noexcept nullptr operator
private protected public return short signed sizeof static static_cast struct switch template this throw
true try typedef typename uint8_t uint32_t unsigned using virtual void volatile while
""".split())

CPP_TY = set("""
Window Color Vector2 Rect Texture Sprite SpriteSheet AnimatedSprite AnimationClip Camera2D Sound Font Key
MouseButton Engine std string vector
""".split())

TOKEN_RE = re.compile(r"""
    (?P<com>//[^\n]*|/\*.*?\*/)
  | (?P<pp>^[ \t]*\#[^\n]*)
  | (?P<str>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')
  | (?P<num>\b\d+(?:\.\d+)?f?\b)
  | (?P<id>[A-Za-z_][A-Za-z0-9_]*)
  | (?P<other>.)
""", re.S | re.M | re.X)


def hl_cpp(src):
    out = []
    tokens = list(TOKEN_RE.finditer(src))
    for i, m in enumerate(tokens):
        kind = m.lastgroup
        text = html.escape(m.group(0), quote=False)
        if kind == "com":
            out.append(f'<span class="tok-com">{text}</span>')
        elif kind == "pp":
            inner = re.sub(r"(&lt;.*?&gt;|&quot;.*?&quot;)", r'<span class="tok-str">\1</span>', text)
            out.append(f'<span class="tok-pp">{inner}</span>')
        elif kind == "str":
            out.append(f'<span class="tok-str">{text}</span>')
        elif kind == "num":
            out.append(f'<span class="tok-num">{text}</span>')
        elif kind == "id":
            word = m.group(0)
            nxt = ""
            for j in range(i + 1, len(tokens)):
                if tokens[j].group(0).strip():
                    nxt = tokens[j].group(0)
                    break
            if word in CPP_KW:
                out.append(f'<span class="tok-kw">{text}</span>')
            elif word in CPP_TY:
                out.append(f'<span class="tok-ty">{text}</span>')
            elif nxt == "(":
                out.append(f'<span class="tok-fn">{text}</span>')
            else:
                out.append(text)
        else:
            out.append(text)
    return "".join(out)


def hl_cmake(src):
    out = []
    for line in src.split("\n"):
        esc = html.escape(line, quote=False)
        esc = re.sub(r"^(\s*)([a-z_]+)(\()", r'\1<span class="tok-fn">\2</span>\3', esc)
        esc = re.sub(r"\b(REQUIRED|PRIVATE|PUBLIC|VERSION)\b", r'<span class="tok-kw">\1</span>', esc)
        esc = re.sub(r"(MacEngine::MacEngine)", r'<span class="tok-ty">\1</span>', esc)
        out.append(esc)
    return "\n".join(out)


def hl_sh(src):
    out = []
    for line in src.split("\n"):
        esc = html.escape(line, quote=False)
        if line.lstrip().startswith("#"):
            esc = f'<span class="tok-com">{esc}</span>'
        else:
            esc = re.sub(r"^(\s*)(sudo |\./\S+|[a-z][\w-]*)", r'\1<span class="tok-shell">\2</span>', esc)
        out.append(esc)
    return "\n".join(out)


TAG_STRIP = re.compile(r"<[^>]+>")


def code(src, lang="cpp", title=None):
    src = src.strip("\n")
    body = {"cpp": hl_cpp, "cmake": hl_cmake, "sh": hl_sh}[lang](src)
    lines = []
    for line in body.split("\n"):
        plain = TAG_STRIP.sub("", line)
        indent = len(plain) - len(plain.lstrip(" "))
        lines.append(f'<span class="ln" style="--i:{indent}">{line if plain.strip() else " "}</span>')
    body = "".join(lines)
    head = f'<div class="code-title"><span>{html.escape(title)}</span></div>' if title else ""
    cls = "code-block has-title" if title else "code-block"
    return f'<div class="{cls}">{head}<pre><code class="lang-{lang}">{body}</code></pre></div>'


def table(headers, rows):
    th = "".join(f"<th>{h}</th>" for h in headers)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def note(body, kind=""):
    return f'<div class="note {kind}">{body}</div>'


# ---------------------------------------------------------------- icons

ICONS = {
    "window": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18"/><circle cx="6.5" cy="6.5" r=".6" fill="currentColor"/><circle cx="9" cy="6.5" r=".6" fill="currentColor"/>',
    "shapes": '<rect x="3" y="12" width="8" height="8" rx="1"/><circle cx="16.5" cy="7.5" r="4.5"/><path d="M14 20l3.5-6 3.5 6z"/>',
    "image": '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-9 9"/>',
    "sprite": '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 17.5h7M17.5 14v7"/>',
    "input": '<rect x="2" y="6" width="20" height="12" rx="2"/><path d="M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7 14h10"/>',
    "sound": '<path d="M11 5L6 9H3v6h3l5 4z"/><path d="M15.5 8.5a5 5 0 010 7M18.5 5.5a9 9 0 010 13"/>',
    "camera": '<circle cx="12" cy="12" r="3"/><path d="M3 7V5a2 2 0 012-2h2M17 3h2a2 2 0 012 2v2M21 17v2a2 2 0 01-2 2h-2M7 21H5a2 2 0 01-2-2v-2"/>',
    "math": '<path d="M4 20L20 4M20 4h-6M20 4v6"/><path d="M4 4v16h16" opacity=".5"/>',
    "time": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "download": '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
    "help": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 015 0c0 1.5-2.5 2-2.5 3.5M12 17h.01"/>',
    "list": '<path d="M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
    "code": '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/>',
    "book": '<path d="M4 5a2 2 0 012-2h13v16H6a2 2 0 00-2 2z"/><path d="M4 19V5"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 010 18M12 3a14 14 0 000 18"/>',
    "chevron": '<path d="M6 9l6 6 6-6"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "moon": '<path d="M20 14.5A8 8 0 019.5 4a8 8 0 1010.5 10.5z"/>',
    "github": None,
}

GITHUB_SVG = '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'


def icon(name):
    if name == "github":
        return GITHUB_SVG
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


# ---------------------------------------------------------------- docs pages

NEW_PAGES = {"sprites"}


MAC_ONLY_API = {"menuSection", "menuItem", "BuildMenubar", "Window::SetIcon"}


def platform_badge(lang):
    title = tr(lang, "Only on macOS for now", "Egyelőre csak macOS-en")
    return f'<span class="badge-platform" title="{title}">macOS</span>'


def new_badge(lang):
    return f'<span class="badge-new">{tr(lang, "New", "Új")}</span>'


DOC_PAGES = [
    ("getting-started", "Getting started", "Első lépések"),
    ("window", "Window & app", "Ablak és alkalmazás"),
    ("drawing", "Drawing", "Rajzolás"),
    ("sprites", "Sprites", "Sprite-ok"),
    ("input", "Input", "Bemenet"),
    ("sound", "Sound", "Hang"),
    ("camera", "Camera", "Kamera"),
    ("math", "Vector2 & Rect", "Vector2 és Rect"),
    ("api", "API list", "API-lista"),
    ("faq", "FAQ", "GYIK"),
]


class Doc:
    def __init__(self, lang):
        self.lang = lang
        self.parts = []
        self.toc = []

    def T(self, en, hu):
        return tr(self.lang, en, hu)

    def h2(self, id, en, hu, suffix=""):
        text = self.T(en, hu) + suffix
        self.toc.append(("h2", id, text))
        self.parts.append(f'<h2 id="{id}">{text}<a class="heading-anchor" href="#{id}" aria-hidden="true">#</a></h2>')

    def h3(self, id, en, hu):
        text = self.T(en, hu)
        self.toc.append(("h3", id, text))
        self.parts.append(f'<h3 id="{id}">{text}<a class="heading-anchor" href="#{id}" aria-hidden="true">#</a></h3>')

    def p(self, en, hu):
        self.parts.append(f"<p>{en if hu is None else self.T(en, hu)}</p>")

    def raw(self, s):
        self.parts.append(s)

    def code(self, src, lang="cpp", title=None):
        self.parts.append(code(src, lang, title))

    def table(self, headers_en, headers_hu, rows):
        headers = [self.T(en, hu) for en, hu in zip(headers_en, headers_hu)]
        conv = []
        for r in rows:
            conv.append([c if isinstance(c, str) else self.T(*c) for c in r])
        self.parts.append(table(headers, conv))

    def note(self, en, hu, kind=""):
        self.parts.append(note(self.T(en, hu), kind))

    def ul(self, items):
        lis = "".join(f"<li>{i if isinstance(i, str) else self.T(*i)}</li>" for i in items)
        self.parts.append(f"<ul>{lis}</ul>")

    def ol(self, items):
        lis = "".join(f"<li>{i if isinstance(i, str) else self.T(*i)}</li>" for i in items)
        self.parts.append(f"<ol>{lis}</ol>")


MEMBER = ("Member", "Tag")
MEANING = ("Meaning", "Jelentés")
FUNC = ("Function", "Függvény")
METHOD = ("Method", "Metódus")
H_MEMBER = ["Member", "Meaning"], ["Tag", "Jelentés"]
H_FUNC = ["Function", "What it does"], ["Függvény", "Mit csinál"]
H_METHOD = ["Method", "What it does"], ["Metódus", "Mit csinál"]


def page_getting_started(d, link):
    d.h2("requirements", "Requirements", "Követelmények")
    d.ul([
        ("macOS 13 or newer (Apple Silicon or Intel)", "macOS 13 vagy újabb (Apple Silicon vagy Intel)"),
        ("Xcode Command Line Tools: <code>xcode-select --install</code>", "Xcode Command Line Tools: <code>xcode-select --install</code>"),
        ("CMake 3.20 or newer", "CMake 3.20 vagy újabb"),
        ("A C++20 compiler (Apple Clang)", "C++20-at ismerő fordító (Apple Clang)"),
    ])

    d.h2("install", "Installation", "Telepítés")
    d.p("There are three ways to install MacEngine. If you are not sure, use the installer.",
        "Háromféleképpen telepítheted a MacEngine-t. Ha nem tudod, melyiket válaszd, használd a telepítőt.")

    d.h3("installer", "Option 1: Installer (easiest)", "1. lehetőség: Telepítő (a legegyszerűbb)")
    d.ol([
        (f'Download <code>MacEngine-{VERSION}.pkg</code> from the <a href="{RELEASE}">latest release</a>.',
         f'Töltsd le a <code>MacEngine-{VERSION}.pkg</code> fájlt a <a href="{RELEASE}">legújabb kiadásból</a>.'),
        ("Double-click it and follow the steps.", "Kattints rá duplán, és kövesd a lépéseket."),
    ])
    d.note(
        "<strong>macOS blocks the installer?</strong><p>The installer is not signed yet. If macOS says it “can’t be opened”, open <b>System Settings → Privacy &amp; Security</b>, scroll down, click <b>Open Anyway</b> next to the MacEngine message, then double-click the installer again.</p>",
        "<strong>A macOS nem engedi megnyitni?</strong><p>A telepítő még nincs aláírva. Ha a macOS azt írja, hogy „nem nyitható meg”, nyisd meg a <b>Rendszerbeállítások → Adatvédelem és biztonság</b> részt, görgess le, kattints a MacEngine üzenet melletti <b>Megnyitás így is</b> (Open Anyway) gombra, majd indítsd újra a telepítőt.</p>",
        "warn")

    d.h3("zip", "Option 2: ZIP", "2. lehetőség: ZIP")
    d.p(f'Download <code>MacEngine-{VERSION}.zip</code> from the <a href="{RELEASE}">latest release</a>. It contains the <code>include</code> and <code>lib</code> folders. Copy them wherever you like and point CMake to that folder:',
        f'Töltsd le a <code>MacEngine-{VERSION}.zip</code> fájlt a <a href="{RELEASE}">legújabb kiadásból</a>. Az <code>include</code> és a <code>lib</code> mappa van benne. Másold őket bárhová, és add meg a mappát a CMake-nek:')
    d.code(f"cmake -S . -B build -DCMAKE_PREFIX_PATH=/path/to/MacEngine-{VERSION}", "sh")

    d.h3("source", "Option 3: Build from source", "3. lehetőség: Fordítás forráskódból")
    d.code("""git clone https://github.com/xGetrey/MacEngine.git
cd MacEngine
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
sudo cmake --install build""", "sh")

    d.p("Options 1 and 3 install MacEngine to <code>/usr/local</code>:",
        "Az 1. és a 3. lehetőség a <code>/usr/local</code> mappába telepít:")
    d.table(["Path", "Content"], ["Útvonal", "Tartalom"], [
        ["<code>/usr/local/lib/libMacEngine.a</code>", ("The library", "A könyvtár")],
        ["<code>/usr/local/include/MacEngine/</code>", ("Header files", "Header fájlok")],
        ["<code>/usr/local/lib/cmake/MacEngine/</code>", ("Files for CMake <code>find_package</code>", "Fájlok a CMake <code>find_package</code>-hez")],
    ])

    d.h2("first-program", "Your first program", "Az első programod")
    d.p("Make a new folder with two files. <code>CMakeLists.txt</code> tells CMake how to build your game:",
        "Csinálj egy új mappát két fájllal. A <code>CMakeLists.txt</code> mondja meg a CMake-nek, hogyan fordítsa le a játékot:")
    d.code("""cmake_minimum_required(VERSION 3.20)
project(MyGame)

set(CMAKE_CXX_STANDARD 20)

find_package(MacEngine REQUIRED)

add_executable(MyGame main.cpp)
target_link_libraries(MyGame PRIVATE MacEngine::MacEngine)""", "cmake", "CMakeLists.txt")
    d.p("<code>main.cpp</code> opens a window and moves a circle with <kbd>A</kbd> and <kbd>D</kbd>:",
        "A <code>main.cpp</code> megnyit egy ablakot, és az <kbd>A</kbd> és <kbd>D</kbd> gombokkal mozgat egy kört:")
    d.code(MAIN_CPP, "cpp", "main.cpp")
    d.p("Build and run it:", "Fordítsd le és futtasd:")
    d.code("""cmake -S . -B build
cmake --build build
./build/MyGame""", "sh")

    d.h2("how-it-works", "How a MacEngine program works", "Hogyan működik egy MacEngine program")
    d.p("Every MacEngine program has the same shape:", "Minden MacEngine program ugyanígy épül fel:")
    d.ol([
        ("<b>Create a window.</b> This also starts the renderer, input and timing.", "<b>Létrehozod az ablakot.</b> Ezzel elindul a rajzolás, a bemenet és az időmérés is."),
        ("<b>Load your resources</b> (textures, sounds) before the loop.", "<b>Betöltöd az erőforrásokat</b> (textúrák, hangok) a ciklus előtt."),
        ("<b>Run the main loop</b> until the window is closed. Each pass is one frame: <code>PollEvents()</code> reads input, then you update your game, then draw everything between <code>BeginDraw()</code> and <code>EndDraw()</code>.",
         "<b>Futtatod a fő ciklust</b>, amíg az ablakot be nem zárják. Minden kör egy képkocka: a <code>PollEvents()</code> beolvassa a bemenetet, utána frissíted a játékot, végül mindent kirajzolsz a <code>BeginDraw()</code> és az <code>EndDraw()</code> között."),
        ("<b>Unload your resources</b> after the loop.", "<b>Felszabadítod az erőforrásokat</b> a ciklus után."),
    ])
    d.note(
        "<strong>Tip</strong><p>Multiply movement by <code>GetDeltaTime()</code> (seconds since the last frame). This way your game runs at the same speed on a 60&nbsp;Hz and a 120&nbsp;Hz display.</p>",
        "<strong>Tipp</strong><p>A mozgást szorozd meg a <code>GetDeltaTime()</code> értékével (az előző képkocka óta eltelt másodpercek). Így a játék ugyanolyan gyors lesz 60&nbsp;Hz-es és 120&nbsp;Hz-es kijelzőn is.</p>",
        "tip")
    d.p("Everything is in the <code>Engine</code> namespace. The examples on this site use <code>using namespace Engine;</code> to keep them short.",
        "Minden az <code>Engine</code> névtérben van. Az oldal példái a rövidség kedvéért a <code>using namespace Engine;</code> sort használják.")

    d.h2("uninstall", "Uninstall", "Eltávolítás")
    d.code("""sudo rm -rf /usr/local/include/MacEngine /usr/local/lib/cmake/MacEngine /usr/local/lib/libMacEngine.a
sudo pkgutil --forget io.github.xgetrey.macengine.MacEngine""", "sh")
    d.p("The second line is only needed if you used the installer.",
        "A második sor csak akkor kell, ha a telepítőt használtad.")


def page_window(d, link):
    d.h2("create", "Creating a window", "Ablak létrehozása")
    d.p("A <code>Window</code> takes a width, a height and a title. A program has one window. Create it before you call any other MacEngine function.",
        "A <code>Window</code> szélességet, magasságot és címet kap. Egy programnak egy ablaka van. Ezt hozd létre először, minden más MacEngine függvény előtt.")
    d.code("""Window window = Window(800, 600, "My Game");
window.SetBackgroundColor(Color(30, 30, 40));

while (!window.ShouldClose()) {
    window.PollEvents();

    BeginDraw();
    EndDraw();
}""")
    d.p("<code>ShouldClose()</code> becomes <code>true</code> when the user closes the window. <code>PollEvents()</code> handles the window and reads keyboard and mouse input, so call it once at the start of every frame.",
        "A <code>ShouldClose()</code> akkor lesz <code>true</code>, amikor a felhasználó bezárja az ablakot. A <code>PollEvents()</code> kezeli az ablakot és beolvassa a billentyűzetet és az egeret, ezért minden képkocka elején hívd meg egyszer.")

    d.h2("settings", "Window settings", "Ablak beállításai")
    d.table(*H_METHOD, [
        ["<code>SetBackgroundColor(color)</code>", ("The color the window is cleared to every frame", "Ezzel a színnel törlődik az ablak minden képkockánál")],
        ["<code>SetResizable(bool)</code>", ("Allow resizing with the mouse", "Átméretezhető legyen-e egérrel")],
        ["<code>SetClosable(bool)</code>", ("Show the close button", "Legyen-e bezárás gomb")],
        ["<code>SetMiniaturizable(bool)</code>", ("Show the minimize button", "Legyen-e kis méret (Dockba tevés) gomb")],
        ["<code>IsResizable()</code>, <code>IsClosable()</code>, <code>IsMiniaturizable()</code>", ("Read the settings above", "A fenti beállítások lekérdezése")],
        ["<code>GetWindowWidth()</code>, <code>GetWindowHeight()</code>", ("Current size of the window", "Az ablak jelenlegi mérete")],
        ["<code>SetIcon(path)</code>" + platform_badge(d.lang), ("Set the Dock icon from an image file. Returns <code>false</code> if the file cannot be loaded.", "Beállítja a Dock ikont egy képfájlból. <code>false</code>-t ad vissza, ha a fájl nem tölthető be.")],
    ])
    d.p("<code>GetWidth()</code> and <code>GetHeight()</code> return the window size from anywhere, without needing the <code>window</code> variable:",
        "A <code>GetWidth()</code> és a <code>GetHeight()</code> bárhonnan visszaadja az ablak méretét, a <code>window</code> változó nélkül is:")
    d.code("""Vector2 center = Vector2(GetWidth() / 2.0f, GetHeight() / 2.0f);""")
    d.p("The window size is in points, not in physical pixels. On a Retina screen one point is 2 × 2 pixels, but you don’t have to care about that: drawing and the mouse use the same points. <code>SetClearColor(color)</code> does the same as <code>window.SetBackgroundColor(color)</code>.",
        "Az ablak mérete pontban van, nem fizikai pixelben. Retina kijelzőn egy pont 2 × 2 pixel, de ezzel nem kell foglalkoznod: a rajzolás és az egér is ugyanezeket a pontokat használja. A <code>SetClearColor(color)</code> ugyanazt csinálja, mint a <code>window.SetBackgroundColor(color)</code>.")

    d.h2("menubar", "Menu bar", "Menüsor", platform_badge(d.lang))
    d.p("MacEngine can add menus to the native macOS menu bar. Build a menu with <code>menuSection</code> and <code>menuItem</code>, register it with <code>registerMenu()</code>, then call <code>BuildMenubar()</code> once after all menus are registered.",
        "A MacEngine menüket tud adni a macOS saját menüsorához. Egy menüt a <code>menuSection</code> és a <code>menuItem</code> függvényekkel építesz fel, a <code>registerMenu()</code> hívással regisztrálod, és miután minden menü kész, egyszer meghívod a <code>BuildMenubar()</code>-t.")
    d.code("""bool paused = false;
bool restart = false;

menuSection("Game")
    .Item(menuItem("Pause").shortcut("p").onClick([&]() { paused = !paused; }))
    .Separator()
    .Item(menuItem("Restart").shortcut("r").onClick([&]() { restart = true; }))
    .registerMenu();

BuildMenubar();

while (!window.ShouldClose()) {
    window.PollEvents();

    if (restart) {
        score = 0;
        playerPos = Vector2(400.0f, 300.0f);
        paused = false;
        restart = false;
    }

    BeginDraw();
    EndDraw();
}""")
    d.p("The click functions run inside <code>PollEvents()</code>. Setting a flag like <code>restart</code> and handling it in the loop keeps your game code in one place.",
        "A kattintásra lefutó függvények a <code>PollEvents()</code>-on belül futnak le. Ha csak beállítasz egy jelzőt (pl. <code>restart</code>), és a ciklusban kezeled, a játék kódja egy helyen marad.")
    d.table(*H_METHOD, [
        ["<code>menuSection(title)</code>", ("Start a new menu", "Új menü kezdése")],
        ["<code>.Item(item)</code>", ("Add an item to the menu", "Elem hozzáadása a menühöz")],
        ["<code>.Separator()</code>", ("Add a dividing line", "Elválasztó vonal hozzáadása")],
        ["<code>.registerMenu()</code>", ("Add the finished menu to the menu bar", "A kész menü hozzáadása a menüsorhoz")],
        ["<code>menuItem(title)</code>", ("Create a menu item", "Menüelem létrehozása")],
        ["<code>.shortcut(key)</code>", ("Keyboard shortcut: <kbd>⌘</kbd> + <code>key</code>", "Gyorsbillentyű: <kbd>⌘</kbd> + <code>key</code>")],
        ["<code>.onClick(function)</code>", ("Function to run when the item is clicked", "A kattintáskor lefutó függvény")],
        ["<code>BuildMenubar()</code>", ("Put all registered menus into the menu bar. Call it once, after the last <code>registerMenu()</code>.", "Az összes regisztrált menüt beteszi a menüsorba. Egyszer hívd meg, az utolsó <code>registerMenu()</code> után.")],
    ])

    d.h2("time", "Time and FPS", "Idő és FPS")
    d.table(*H_FUNC, [
        ["<code>GetDeltaTime()</code>", ("Seconds since the last frame. Multiply movement by it.", "Az előző képkocka óta eltelt idő másodpercben. A mozgást ezzel szorozd.")],
        ["<code>GetFPS()</code>", ("Frames per second", "Képkocka másodpercenként")],
        ["<code>SetTargetFps(fps)</code>", ("Limit the frame rate. Values below 10 become 10.", "Korlátozza a képkockasebességet. A 10 alatti értékből 10 lesz.")],
        ["<code>GetTargetFps()</code>", ("The current limit. <code>0</code> means no limit, this is the default.", "A jelenlegi korlát. A <code>0</code> azt jelenti, hogy nincs korlát, ez az alapállapot.")],
        ["<code>DrawFPS(position)</code>", ("Draw the FPS counter on screen", "Kirajzolja az FPS-számlálót")],
    ])
    d.code("""SetTargetFps(60);

while (!window.ShouldClose()) {
    window.PollEvents();

    BeginDraw();
    DrawFPS({10.0f, 10.0f});
    EndDraw();
}""")
    d.p("Without a limit the game runs at the refresh rate of the display (60&nbsp;Hz, 120&nbsp;Hz, …). In 0.3 the limit cannot be turned off again after <code>SetTargetFps</code>: <code>0</code> also becomes 10.",
        "Korlát nélkül a játék a kijelző frissítési gyakoriságával fut (60&nbsp;Hz, 120&nbsp;Hz, …). A 0.3-ban a <code>SetTargetFps</code> után a korlát nem kapcsolható ki újra: a <code>0</code>-ból is 10 lesz.")

    d.h2("antialiasing", "Antialiasing", "Élsimítás")
    d.p("MacEngine smooths the edges of shapes with MSAA. The default is 4 samples. More samples look smoother but cost more. Use <code>1</code> to turn it off.",
        "A MacEngine MSAA-val simítja az alakzatok széleit. Az alapérték 4 minta. Több minta szebb, de lassabb. Az <code>1</code> kikapcsolja.")
    d.code("""SetAntialiasing(8);
int samples = GetAntialiasing();""")
    d.p("The possible sample counts are <code>1</code>, <code>2</code>, <code>4</code> and <code>8</code>. Other numbers are rounded down to the nearest one the Mac supports (for example <code>6</code> becomes <code>4</code>, <code>16</code> becomes <code>8</code>). The change takes effect at the next <code>EndDraw()</code>, and <code>GetAntialiasing()</code> returns the value that is really used.",
        "A lehetséges mintaszám <code>1</code>, <code>2</code>, <code>4</code> és <code>8</code>. Más számokat a legközelebbi kisebb, a Mac által támogatott értékre kerekít (pl. a <code>6</code>-ból <code>4</code>, a <code>16</code>-ból <code>8</code> lesz). A változás a következő <code>EndDraw()</code>-nál lép életbe, és a <code>GetAntialiasing()</code> a ténylegesen használt értéket adja vissza.")

    d.h2("screen", "Screen information", "Képernyő adatai", platform_badge(d.lang))
    d.p("<code>DisplayMetrics</code> tells you about the main screen (the one with the active window). Sizes are in points, like the window size.",
        "A <code>DisplayMetrics</code> a fő képernyő adatait adja meg (amelyiken az aktív ablak van). A méretek pontban vannak, ahogy az ablak mérete is.")
    d.code("""float hz = DisplayMetrics.GetDisplayHz();
int screenWidth = DisplayMetrics.GetWidth();""")
    d.table(*H_METHOD, [
        ["<code>GetWidth()</code>, <code>GetHeight()</code>", ("Size of the whole screen", "A teljes képernyő mérete")],
        ["<code>GetVisibleWidth()</code>, <code>GetVisibleHeight()</code>", ("Size without the menu bar and the Dock", "A méret a menüsor és a Dock nélkül")],
        ["<code>GetScaleFactor()</code>", ("<code>2</code> on Retina screens, <code>1</code> on normal ones", "Retina kijelzőn <code>2</code>, normál kijelzőn <code>1</code>")],
        ["<code>GetDisplayHz()</code>", ("Refresh rate of the screen (for example <code>60</code> or <code>120</code>)", "A képernyő frissítési gyakorisága (pl. <code>60</code> vagy <code>120</code>)")],
        ["<code>GetDisplayID()</code>", ("Name of the screen, like “Built-in Retina Display”", "A képernyő neve, pl. „Built-in Retina Display”")],
        ["<code>isHDRSupported()</code>", ("Whether the screen can show HDR", "Tud-e HDR-t megjeleníteni a képernyő")],
    ])


def page_drawing(d, link):
    d.h2("frame", "Drawing a frame", "Egy képkocka rajzolása")
    d.p("Everything you draw goes between <code>BeginDraw()</code> and <code>EndDraw()</code>. <code>EndDraw()</code> puts the finished frame on the screen. Things are drawn in order, so what you draw later is on top.",
        "Mindent a <code>BeginDraw()</code> és az <code>EndDraw()</code> között rajzolsz. Az <code>EndDraw()</code> teszi ki a kész képet a képernyőre. A rajzolás sorrendben történik, ami később jön, az kerül felülre.")
    d.p("Positions are in points. On a normal screen a point is one pixel, on a Retina screen it is 2 × 2 pixels, so your game looks the same size on both. <code>(0, 0)</code> is the top-left corner of the window, <code>x</code> grows to the right and <code>y</code> grows down.",
        "A pozíciók pontban vannak. Normál kijelzőn egy pont egy pixel, Retina kijelzőn 2 × 2 pixel, így a játék mindkettőn ugyanakkorának látszik. A <code>(0, 0)</code> az ablak bal felső sarka, az <code>x</code> jobbra, az <code>y</code> lefelé nő.")
    d.p("<code>EndDraw()</code> calls <code>Present()</code>, which sends the frame to the screen. You don’t need to call <code>Present()</code> yourself.",
        "Az <code>EndDraw()</code> meghívja a <code>Present()</code>-et, ami kiküldi a képet a képernyőre. A <code>Present()</code>-et nem kell magadnak meghívnod.")

    d.h2("colors", "Colors", "Színek")
    d.p("A <code>Color</code> is made from red, green, blue and alpha values from <code>0</code> to <code>255</code>. Alpha is optional, the default is <code>255</code> (fully visible).",
        "A <code>Color</code> piros, zöld, kék és alfa értékből áll, mindegyik <code>0</code> és <code>255</code> között. Az alfa elhagyható, alapértéke <code>255</code> (teljesen látható).")
    d.code("""Color yellow = Color(255, 200, 0);
Color seeThrough = Color(255, 255, 255, 120);""")
    d.p("Inside, a color is stored as four <code>float</code> fields from <code>0.0</code> to <code>1.0</code>: <code>red</code>, <code>green</code>, <code>blue</code> and <code>alpha</code>. If you change a field directly, use this range: <code>color.alpha = 0.5f;</code> is half transparent. <code>Color()</code> with no values is black and fully visible.",
        "Belül a szín négy <code>float</code> mezőben van tárolva, <code>0.0</code> és <code>1.0</code> között: <code>red</code>, <code>green</code>, <code>blue</code> és <code>alpha</code>. Ha egy mezőt közvetlenül módosítasz, ezt a tartományt használd: a <code>color.alpha = 0.5f;</code> félig átlátszó. Az érték nélküli <code>Color()</code> fekete, és teljesen látszik.")

    d.h2("shapes", "Shapes", "Alakzatok")
    d.code("""DrawRect(Rect(50.0f, 50.0f, 200.0f, 100.0f), Color(90, 120, 255));
DrawRectLines(Rect(300.0f, 50.0f, 200.0f, 100.0f), Color(255, 255, 255), 3);
DrawCircle({150.0f, 300.0f}, 60.0f, Color(255, 200, 0));
DrawLine({300.0f, 250.0f}, {500.0f, 350.0f}, Color(240, 110, 95), 4);
DrawPolygon({650.0f, 300.0f}, 60.0f, 6, Color(150, 230, 170));""")
    d.table(*H_FUNC, [
        ["<code>DrawRect(rect, color)</code>", ("Filled rectangle", "Kitöltött téglalap")],
        ["<code>DrawRectLines(rect, color, thickness = 1)</code>", ("Rectangle outline", "Téglalap körvonala")],
        ["<code>DrawCircle(center, radius, color)</code>", ("Filled circle", "Kitöltött kör")],
        ["<code>DrawSemicircle(center, radius, rotate, color)</code>", ("Half circle. With <code>rotate = 0</code> the round side faces down, and <code>rotate</code> turns it clockwise in degrees (<code>180</code>: round side up).", "Félkör. <code>rotate = 0</code> esetén a kerek oldala lefelé néz, a <code>rotate</code> az óramutató járása szerint forgatja fokban (<code>180</code>: kerek oldal felfelé).")],
        ["<code>DrawLine(from, to, color, thickness = 1)</code>", ("Line", "Vonal")],
        ["<code>DrawRoundedLine(from, to, color, thickness = 1)</code>", ("Line with rounded ends", "Lekerekített végű vonal")],
        ["<code>DrawPolygon(center, size, vertices, color)</code>", ("Regular polygon (triangle, hexagon, …). <code>size</code> is the radius: the distance from the center to each corner. A triangle points up, a square stands on its side. Nothing is drawn with fewer than 3 corners or a <code>size</code> below 1.", "Szabályos sokszög (háromszög, hatszög, …). A <code>size</code> a sugár: a középpont és a csúcsok távolsága. A háromszög csúcsa felfelé néz, a négyzet az oldalán áll. 3-nál kevesebb csúcs vagy 1-nél kisebb <code>size</code> esetén nem rajzol semmit.")],
    ])
    d.p("<code>thickness</code> is in points. Always use a radius greater than <code>0</code>.",
        "A <code>thickness</code> pontban értendő. A sugár mindig legyen <code>0</code>-nál nagyobb.")

    d.h2("textures", "Textures", "Textúrák")
    d.p("A <code>Texture</code> is an image loaded into the GPU. MacEngine can load PNG and JPG files. Load textures before the main loop and unload them when you are done.",
        "A <code>Texture</code> egy kép, amit a videókártya memóriájába töltesz. A MacEngine PNG és JPG fájlokat tud betölteni. A textúrákat a fő ciklus előtt töltsd be, és a végén szabadítsd fel.")
    d.code("""Texture ship = LoadTexture("ship.png");

while (!window.ShouldClose()) {
    window.PollEvents();

    BeginDraw();
    DrawTexture(ship, {100.0f, 100.0f}, Color(255, 255, 255));
    DrawTextureEx(ship, {300.0f, 100.0f}, 45.0f, 2.0f, Color(255, 255, 255));
    EndDraw();
}

UnloadTexture(ship);""")
    d.table(*H_FUNC, [
        ["<code>LoadTexture(path)</code>", ("Load a PNG or JPG file", "PNG vagy JPG fájl betöltése")],
        ["<code>LoadTextureFromPixels(rgba, width, height)</code>", ("Make a texture from RGBA bytes", "Textúra RGBA bájtokból")],
        ["<code>UnloadTexture(texture)</code>", ("Free the texture", "A textúra felszabadítása")],
        ["<code>DrawTexture(texture, position, tint)</code>", ("Draw with the top-left corner at <code>position</code>", "Kirajzolás, a bal felső sarok a <code>position</code>-nél")],
        ["<code>DrawTextureEx(texture, position, rotation, scale, tint)</code>", ("Draw rotated (degrees, clockwise) and scaled. It turns around the top-left corner.", "Kirajzolás forgatva (fokban, az óramutató járása szerint) és nagyítva. A bal felső sarok körül forog.")],
        ["<code>DrawTexturePro(texture, source, dest, origin, rotation, tint)</code>", ("Draw part of a texture (<code>source</code>) into a rectangle (<code>dest</code>). A negative source width or height flips the image.", "A textúra egy részét (<code>source</code>) rajzolja egy téglalapba (<code>dest</code>). Negatív forrásszélesség vagy -magasság tükrözi a képet.")],
    ])
    d.h3("texture-pro", "DrawTexturePro step by step", "A DrawTexturePro lépésről lépésre")
    d.ul([
        ("<code>source</code>: which part of the image to use, in pixels of the image. <code>Rect(0, 0, texture.width, texture.height)</code> is the whole image.",
         "<code>source</code>: a kép melyik részét használja, a kép pixeleiben. A <code>Rect(0, 0, texture.width, texture.height)</code> az egész kép."),
        ("<code>dest</code>: where and how big to draw it on the screen. Its size stretches the image.",
         "<code>dest</code>: hova és mekkorában rajzolja a képernyőre. A mérete megnyújtja a képet."),
        ("<code>origin</code>: a point inside <code>dest</code>, measured from its top-left corner in points. This point is placed at <code>dest.x, dest.y</code>, and the image turns around it. <code>(0, 0)</code> means the top-left corner, <code>(dest.width / 2, dest.height / 2)</code> means the center.",
         "<code>origin</code>: egy pont a <code>dest</code>-en belül, a bal felső sarkától mérve, pontban. Ez a pont kerül a <code>dest.x, dest.y</code> helyre, és a kép e körül forog. A <code>(0, 0)</code> a bal felső sarok, a <code>(dest.width / 2, dest.height / 2)</code> a közép."),
        ("<code>rotation</code>: degrees, clockwise.", "<code>rotation</code>: fokban, az óramutató járása szerint."),
    ])
    d.code("""Rect source = Rect(0.0f, 0.0f, ship.width, ship.height);
Rect dest = Rect(400.0f, 300.0f, 64.0f, 64.0f);
Vector2 origin = Vector2(32.0f, 32.0f);

DrawTexturePro(ship, source, dest, origin, angle, Color(255, 255, 255));""")
    d.p("This draws the ship 64 × 64 big with its center at <code>(400, 300)</code>, turning around its center.",
        "Ez 64 × 64-es méretben rajzolja ki a hajót úgy, hogy a közepe a <code>(400, 300)</code> pontra kerül, és a közepe körül forog.")
    d.p("The <code>tint</code> color multiplies the image. White leaves it unchanged.",
        "A <code>tint</code> szín megszorozza a képet. A fehér nem változtat rajta.")
    d.note(
        f'<strong>Tip</strong><p>For game characters, <a href="{link("sprites")}">sprites</a> are easier: they remember size, rotation, tint and flipping for you.</p>',
        f'<strong>Tipp</strong><p>Játékfigurákhoz kényelmesebbek a <a href="{link("sprites")}">sprite-ok</a>: megjegyzik a méretet, forgatást, színezést és tükrözést.</p>',
        "tip")

    d.h2("text", "Text", "Szöveg")
    d.p("MacEngine has a built-in bitmap font, so you can draw text without loading anything. Text is read as UTF-8. The font has the English letters, numbers, punctuation and the Hungarian accented letters (<code>á é í ó ö ő ú ü ű</code> and their capitals). Any other character, like <code>ä</code>, <code>ñ</code>, Cyrillic letters or emoji, is drawn as <code>?</code>.",
        "A MacEngine-ben van beépített bitmap betűtípus, így semmit sem kell betöltened a szövegrajzoláshoz. A szöveget UTF-8-ként olvassa. A betűtípusban az angol betűk, a számok, az írásjelek és a magyar ékezetes betűk vannak (<code>á é í ó ö ő ú ü ű</code> és a nagybetűik). Minden más karakter, például az <code>ä</code>, az <code>ñ</code>, a cirill betűk vagy az emojik, <code>?</code> jelként jelenik meg.")
    d.code("""DrawText("Score: " + std::to_string(score), {20.0f, 20.0f}, 24.0f, Color(255, 255, 255));

Vector2 size = MeasureText("Game over", 48.0f);
DrawText("Game over", {(GetWidth() - size.x) / 2.0f, 200.0f}, 48.0f, Color(240, 110, 95));""")
    d.table(*H_FUNC, [
        ["<code>DrawText(text, position, fontSize, color)</code>", ("Draw text with the top-left corner at <code>position</code>", "Szöveg kirajzolása, a bal felső sarok a <code>position</code>-nél")],
        ["<code>MeasureText(text, fontSize)</code>", ("Width and height of the text in pixels", "A szöveg szélessége és magassága pixelben")],
        ["<code>DrawTextEx(font, text, position, fontSize, spacing, color)</code>", ("Draw with a given font and letter spacing", "Kirajzolás adott betűtípussal és betűközzel")],
        ["<code>MeasureTextEx(font, text, fontSize, spacing)</code>", ("Measure with a given font and letter spacing", "Mérés adott betűtípussal és betűközzel")],
        ["<code>GetDefaultFont()</code>", ("The built-in font", "A beépített betűtípus")],
    ])


def page_sprites(d, link):
    d.raw('<figure class="media" style="margin-bottom:1.6em">' + video("sprites", 960, 616, d.T("Sprites, sprite sheets and animated sprites in MacEngine 0.3", "Sprite-ok, sprite sheetek és animált sprite-ok a MacEngine 0.3-ban"), d.lang) + '</figure>')

    d.h2("sprite", "Sprite", "Sprite")
    d.p("A <code>Sprite</code> stores how an image looks: texture, size, rotation, origin, tint and flipping. It does not store a position, you pass it to <code>draw()</code>. This way one sprite can be drawn in many places.",
        "A <code>Sprite</code> azt tárolja, hogyan néz ki egy kép: textúra, méret, forgatás, középpont, színezés és tükrözés. Pozíciót nem tárol, azt a <code>draw()</code>-nak adod át. Így egy sprite-ot sok helyre is kirajzolhatsz.")
    d.code("""Texture treeTexture = LoadTexture("tree.png");

Sprite tree = Sprite(treeTexture);
tree.setScale(2.0f);
tree.tint = Color(255, 120, 120);
tree.flipX = true;
tree.angle = 45.0f;

tree.draw({400.0f, 300.0f});""")
    d.table(*H_MEMBER, [
        ["<code>width</code>, <code>height</code>", ("Drawn size in pixels. Defaults to the image size.", "A kirajzolt méret pixelben. Alapból a kép mérete.")],
        ["<code>angle</code>", ("Rotation in degrees", "Forgatás fokban")],
        ["<code>origin</code>", ("Pivot point from <code>0</code> to <code>1</code>. The default <code>(0.5, 0.5)</code> is the center, so the position passed to <code>draw()</code> is the center of the sprite.", "Forgáspont <code>0</code> és <code>1</code> között. Az alapérték <code>(0.5, 0.5)</code> a közép, így a <code>draw()</code>-nak átadott pozíció a sprite közepe.")],
        ["<code>tint</code>", ("Color multiplier. Default is white (no change).", "Színszorzó. Alapból fehér (nem változtat).")],
        ["<code>flipX</code>, <code>flipY</code>", ("Mirror the image", "A kép tükrözése")],
        ["<code>texture</code>", ("The texture the sprite draws from", "A textúra, amiből a sprite rajzol")],
        ["<code>source</code>", ("The part of the texture that is drawn. The whole image for <code>Sprite(texture)</code>, one cell for <code>Sprite(sheet, row, column)</code>.", "A textúra kirajzolt része. <code>Sprite(texture)</code> esetén az egész kép, <code>Sprite(sheet, row, column)</code> esetén egy cella.")],
    ])
    d.table(*H_METHOD, [
        ["<code>draw(position)</code>", ("Draw the sprite", "A sprite kirajzolása")],
        ["<code>setScale(scale)</code>", ("Set the size to the original size times <code>scale</code>", "A méretet az eredeti méret <code>scale</code>-szeresére állítja")],
        ["<code>resetSize()</code>", ("Set the size back to the original size", "Visszaállítja az eredeti méretet")],
        ["<code>lookAt(position, target, offset = 0)</code>", ("Rotate toward <code>target</code>. <code>offset</code> is in degrees and is added to the angle. Leave it out if the image faces right. Use <code>90</code> for an image facing up.", "A <code>target</code> felé forgatja. Az <code>offset</code> fokban van, és hozzáadódik a szöghöz. Hagyd el, ha a kép jobbra néz. Felfelé néző képhez <code>90</code> kell.")],
        ["<code>getBounds(position)</code>", ("Axis-aligned <code>Rect</code> around the sprite, rotation included", "A sprite köré illő, tengelyekkel párhuzamos <code>Rect</code>, a forgatással együtt")],
    ])
    d.p("A sprite does not own its texture. Many sprites can share one texture, so call <code>UnloadTexture</code> yourself when you no longer need it.",
        "A sprite nem birtokolja a textúráját. Sok sprite használhatja ugyanazt a textúrát, ezért az <code>UnloadTexture</code>-t neked kell meghívnod, amikor már nincs rá szükség.")

    d.h3("look-at", "Example: aim at the mouse", "Példa: célzás az egérrel")
    d.code("""Vector2 turretPos = Vector2(400.0f, 300.0f);

turret.lookAt(turretPos, GetMousePos());
turret.draw(turretPos);""")

    d.h3("custom", "Your own sprite type", "Saját sprite típus")
    d.p("<code>draw()</code> is <code>virtual</code>, so you can make your own sprite type by inheriting from <code>Sprite</code>:",
        "A <code>draw()</code> <code>virtual</code>, így saját sprite típust is készíthetsz a <code>Sprite</code>-ból örökölve:")
    d.code("""struct ShadowSprite : Sprite {
    using Sprite::Sprite;

    void draw(Vector2 position) const override {
        Sprite shadow = *this;
        shadow.tint = Color(0, 0, 0, 100);
        shadow.draw(position + Vector2(6.0f, 6.0f));
        Sprite::draw(position);
    }
};""")

    d.h2("sprite-sheet", "Sprite sheets", "Sprite sheetek")
    d.p("A <code>SpriteSheet</code> splits an image into a grid of equal cells. It is created with the number of rows and columns:",
        "A <code>SpriteSheet</code> egy képet egyforma cellákból álló rácsra oszt. A sorok és oszlopok számával hozod létre:")
    d.code("""Texture playerTexture = LoadTexture("player.png");
SpriteSheet sheet = SpriteSheet(playerTexture, 8, 5);

Sprite icon = Sprite(sheet, 2, 0);""")
    d.p("<code>Sprite(sheet, row, column)</code> makes a sprite from a single cell. Rows and columns start at <code>0</code>.",
        "A <code>Sprite(sheet, row, column)</code> egyetlen cellából készít sprite-ot. A sorok és oszlopok <code>0</code>-tól számozódnak.")
    d.table(*H_METHOD, [
        ["<code>cellWidth()</code>, <code>cellHeight()</code>", ("Size of one cell in pixels of the image: the image size divided by the columns or rows, rounded down to a whole number", "Egy cella mérete a kép pixeleiben: a kép mérete osztva az oszlopok vagy sorok számával, lefelé kerekítve egész számra")],
        ["<code>getCell(row, column)</code>", ("The <code>Rect</code> of a cell inside the image", "Egy cella <code>Rect</code>-je a képen belül")],
    ])

    d.h2("animated-sprite", "Animated sprites", "Animált sprite-ok")
    d.p("An <code>AnimatedSprite</code> is a <code>Sprite</code> that plays clips from a sprite sheet. A clip is one row of the sheet:",
        "Az <code>AnimatedSprite</code> egy olyan <code>Sprite</code>, ami klipeket játszik le egy sprite sheetből. Egy klip a sheet egy sora:")
    d.code("""AnimatedSprite player = AnimatedSprite(sheet);
player.addClip("idle", 0, 5, 5.0f);
player.addClip("run", 2, 5, 10.0f);
player.addClip("die", 6, 5, 8.0f, false);
player.setScale(2.0f);

while (!window.ShouldClose()) {
    window.PollEvents();

    if (IsPhysicalKeyDown(Key::D)) player.play("run");
    else player.play("idle");

    player.update();

    BeginDraw();
    player.draw({400.0f, 300.0f});
    EndDraw();
}""")
    d.p("<code>addClip(name, row, frameCount, fps, loop = true)</code> adds a clip. Call <code>update()</code> once per frame to advance the animation.",
        "Az <code>addClip(name, row, frameCount, fps, loop = true)</code> hozzáad egy klipet. Az <code>update()</code>-et minden képkockánál egyszer hívd meg, ez lépteti az animációt.")
    d.p("<code>play(name)</code> can be called every frame: if the clip is already playing, it keeps going instead of restarting. A clip that has finished (not looping) restarts when you play it again. If there is no clip with that name, nothing happens and the current clip keeps playing. Adding a clip with a name that already exists does nothing either.",
        "A <code>play(name)</code> minden képkockánál hívható: ha a klip már megy, folytatódik, nem indul újra. Egy véget ért (nem ismétlődő) klip újraindul, ha megint lejátszod. Ha nincs ilyen nevű klip, nem történik semmi, és a jelenlegi klip megy tovább. Ha olyan névvel adsz hozzá klipet, ami már létezik, az sem csinál semmit.")
    d.p("A new <code>AnimatedSprite</code> shows the top-left cell of the sheet and plays nothing until you call <code>play()</code>.",
        "Egy új <code>AnimatedSprite</code> a sheet bal felső celláját mutatja, és nem játszik le semmit, amíg nem hívod meg a <code>play()</code>-t.")
    d.table(["Member / method", "Meaning"], ["Tag / metódus", "Jelentés"], [
        ["<code>play(name)</code>", ("Start a clip", "Klip indítása")],
        ["<code>stop()</code>", ("Stop and go back to the first frame", "Leállítás és vissza az első képkockára")],
        ["<code>pause()</code>, <code>resume()</code>", ("Pause and continue where it stopped", "Szüneteltetés és folytatás ott, ahol megállt")],
        ["<code>isPlaying()</code>", ("<code>true</code> from <code>play()</code> or <code>resume()</code> until <code>stop()</code> or <code>pause()</code>. It stays <code>true</code> when a non-looping clip has finished, use <code>isFinished()</code> for that.", "A <code>play()</code> vagy a <code>resume()</code> után <code>true</code>, a <code>stop()</code> vagy a <code>pause()</code> után <code>false</code>. Akkor is <code>true</code> marad, ha egy nem ismétlődő klip véget ért, arra az <code>isFinished()</code> való.")],
        ["<code>isFinished()</code>", ("Whether a non-looping clip is showing its last frame. Always <code>false</code> for looping clips.", "Egy nem ismétlődő klip az utolsó képkockáját mutatja-e. Ismétlődő klipnél mindig <code>false</code>.")],
        ["<code>setFrame(frame)</code>", ("Jump to a frame of the current clip. Numbers that are too big or below <code>0</code> are moved to the last or the first frame.", "Ugrás a jelenlegi klip egy képkockájára. A túl nagy vagy <code>0</code> alatti számból az utolsó vagy az első képkocka lesz.")],
        ["<code>speed</code>", ("Speed multiplier. <code>2</code> is twice as fast, <code>0.5</code> is half speed, <code>0</code> stops the animation.", "Sebességszorzó. A <code>2</code> kétszer olyan gyors, a <code>0.5</code> fele olyan gyors, a <code>0</code> megállítja az animációt.")],
        ["<code>loopCount</code>", ("How many times a looping clip has played since <code>play()</code>", "Hányszor futott le egy ismétlődő klip a <code>play()</code> óta")],
        ["<code>currentClip</code>, <code>currentFrame</code>", ("Index of the playing clip in <code>clips</code> (<code>-1</code> before the first <code>play()</code>) and of the shown frame. Read them, but change them with <code>play()</code> and <code>setFrame()</code>.", "A lejátszott klip sorszáma a <code>clips</code>-ben (az első <code>play()</code> előtt <code>-1</code>) és a mutatott képkocka sorszáma. Olvasd őket, de a <code>play()</code>-jel és a <code>setFrame()</code>-mel változtasd.")],
        ["<code>clips</code>, <code>sheet</code>", ("The added clips (<code>AnimationClip</code>: <code>name</code>, <code>row</code>, <code>frameCount</code>, <code>fps</code>, <code>loop</code>) and the sprite sheet", "A hozzáadott klipek (<code>AnimationClip</code>: <code>name</code>, <code>row</code>, <code>frameCount</code>, <code>fps</code>, <code>loop</code>) és a sprite sheet")],
    ])
    d.p("Everything from <code>Sprite</code> works on animated sprites too (<code>tint</code>, <code>flipX</code>, <code>angle</code>, <code>lookAt</code>, …).",
        "Minden, ami a <code>Sprite</code>-nál működik, az animált sprite-oknál is működik (<code>tint</code>, <code>flipX</code>, <code>angle</code>, <code>lookAt</code>, …).")

    d.h3("one-shot", "Example: play once, then go back", "Példa: egyszer lejátszani, aztán vissza")
    d.code("""player.addClip("attack", 4, 6, 12.0f, false);

bool attacking = false;

if (IsKeyPressed(Key::Space)) attacking = true;

if (attacking) {
    player.play("attack");
    if (player.isFinished()) attacking = false;
} else {
    player.play("idle");
}

player.update();""")


def page_input(d, link):
    d.h2("keyboard", "Keyboard", "Billentyűzet")
    d.p("MacEngine has two kinds of key checks:", "A MacEngine kétféleképpen tudja figyelni a billentyűket:")
    d.ul([
        ("<b>By label</b> (<code>IsKeyDown</code>): the letter printed on the key. On a German keyboard <code>Key::Z</code> is the key with “Z” on it.",
         "<b>Felirat szerint</b> (<code>IsKeyDown</code>): a gombra nyomtatott betű. Magyar billentyűzeten a <code>Key::Z</code> az a gomb, amin „Z” van."),
        ("<b>By position</b> (<code>IsPhysicalKeyDown</code>): where the key is on a US keyboard. <code>Key::W</code>, <code>Key::A</code>, <code>Key::S</code>, <code>Key::D</code> are always in the same place, whatever the layout.",
         "<b>Hely szerint</b> (<code>IsPhysicalKeyDown</code>): hol van a gomb egy amerikai billentyűzeten. A <code>Key::W</code>, <code>Key::A</code>, <code>Key::S</code>, <code>Key::D</code> mindig ugyanott van, bármilyen kiosztásnál."),
    ])
    d.note(
        "<strong>Which one should I use?</strong><p>Use the physical version for movement (WASD), so it works on every keyboard. Use the label version for shortcuts like <kbd>P</kbd> for pause, where the letter matters.</p>",
        "<strong>Melyiket használjam?</strong><p>Mozgáshoz (WASD) a fizikait, így minden billentyűzeten jó helyen lesz. Olyan gyorsbillentyűkhöz, ahol a betű számít (pl. <kbd>P</kbd> a szünethez), a felirat szerintit.</p>",
        "tip")
    d.code("""if (IsPhysicalKeyDown(Key::W)) pos.y -= speed * GetDeltaTime();
if (IsPhysicalKeyDown(Key::S)) pos.y += speed * GetDeltaTime();

if (IsKeyPressed(Key::P)) paused = !paused;
if (IsKeyPressed(Key::Escape)) break;""")
    d.table(*H_FUNC, [
        ["<code>IsKeyDown(key)</code>", ("Held down right now", "Éppen le van nyomva")],
        ["<code>IsKeyPressed(key)</code>", ("Pressed in this frame (only once)", "Ebben a képkockában nyomták le (csak egyszer)")],
        ["<code>IsKeyReleased(key)</code>", ("Released in this frame", "Ebben a képkockában engedték fel")],
        ["<code>IsKeyPressedRepeat(key)</code>", ("Pressed, or repeated by the system while held (like in a text field)", "Lenyomták, vagy nyomva tartva a rendszer ismétli (mint egy szövegmezőben)")],
        ["<code>IsPhysicalKeyDown(key)</code>", ("Like <code>IsKeyDown</code>, by position", "Mint az <code>IsKeyDown</code>, hely szerint")],
        ["<code>IsPhysicalKeyPressed(key)</code>", ("Like <code>IsKeyPressed</code>, by position", "Mint az <code>IsKeyPressed</code>, hely szerint")],
        ["<code>IsPhysicalKeyReleased(key)</code>", ("Like <code>IsKeyReleased</code>, by position", "Mint az <code>IsKeyReleased</code>, hely szerint")],
    ])

    d.h3("keys", "Keys", "Billentyűk")
    d.table(["Group", "Values"], ["Csoport", "Értékek"], [
        [("Letters", "Betűk"), "<code>Key::A</code> … <code>Key::Z</code>"],
        [("Numbers", "Számok"), "<code>Key::Num0</code> … <code>Key::Num9</code>"],
        [("Function keys", "Funkcióbillentyűk"), "<code>Key::F1</code> … <code>Key::F12</code>"],
        [("Arrows", "Nyilak"), "<code>Key::Left</code>, <code>Key::Right</code>, <code>Key::Up</code>, <code>Key::Down</code>"],
        [("Special", "Speciális"), "<code>Key::Space</code>, <code>Key::Enter</code>, <code>Key::Escape</code>, <code>Key::Tab</code>, <code>Key::Backspace</code>"],
        [("Modifiers", "Módosítók"), "<code>Key::LeftShift</code>, <code>Key::RightShift</code>, <code>Key::LeftControl</code>, <code>Key::RightControl</code>, <code>Key::LeftOption</code>, <code>Key::RightOption</code>, <code>Key::LeftCommand</code>, <code>Key::RightCommand</code>"],
    ])

    d.h2("mouse", "Mouse", "Egér")
    d.code("""Vector2 mouse = GetMousePos();

if (IsMouseButtonPressed(MouseButton::Left)) {
    if (button.contains(mouse)) StartGame();
}

zoom += GetScrollY() * 0.1f;""")
    d.table(*H_FUNC, [
        ["<code>IsMouseButtonDown(button)</code>", ("Held down right now", "Éppen le van nyomva")],
        ["<code>IsMouseButtonPressed(button)</code>", ("Pressed in this frame", "Ebben a képkockában nyomták le")],
        ["<code>IsMouseButtonReleased(button)</code>", ("Released in this frame", "Ebben a képkockában engedték fel")],
        ["<code>GetMousePos()</code>, <code>GetMouseX()</code>, <code>GetMouseY()</code>", ("Mouse position in the window", "Az egér helye az ablakban")],
        ["<code>GetMouseDeltaX()</code>, <code>GetMouseDeltaY()</code>", ("How far the mouse moved in this frame", "Mennyit mozdult az egér ebben a képkockában")],
        ["<code>GetScrollX()</code>, <code>GetScrollY()</code>", ("Scroll amount in this frame (trackpad or wheel)", "Görgetés ebben a képkockában (trackpad vagy görgő)")],
    ])
    d.p("Buttons: <code>MouseButton::Left</code>, <code>MouseButton::Right</code>, <code>MouseButton::Middle</code>.",
        "Gombok: <code>MouseButton::Left</code>, <code>MouseButton::Right</code>, <code>MouseButton::Middle</code>.")
    d.ul([
        ("<b>Position:</b> <code>(0, 0)</code> is the top-left corner of the window, <code>x</code> grows to the right, <code>y</code> grows down. It uses the same points as drawing, so you can compare it with your shapes directly. The position is updated when the mouse moves or a button is pressed. It is screen-based, so with a camera use <code>ScreenToWorld</code>.",
         "<b>Pozíció:</b> a <code>(0, 0)</code> az ablak bal felső sarka, az <code>x</code> jobbra, az <code>y</code> lefelé nő. Ugyanazokat a pontokat használja, mint a rajzolás, így közvetlenül összevetheted az alakzataiddal. A pozíció akkor frissül, ha az egér mozog, vagy megnyomnak egy gombot. A képernyőhöz képest értendő, kamerával használd a <code>ScreenToWorld</code>-et."),
        ("<b>Movement:</b> <code>GetMouseDeltaX/Y</code> are positive when the mouse moves right or down. They also work while a button is held (dragging).",
         "<b>Mozgás:</b> a <code>GetMouseDeltaX/Y</code> pozitív, ha az egér jobbra vagy lefelé mozdul. Gombot nyomva tartva (húzás közben) is működik."),
        ("<b>Scrolling:</b> <code>GetScrollY()</code> is positive when you scroll up (the direction that moves a web page toward its top) and negative when you scroll down. The direction follows the macOS “Natural scrolling” setting. A mouse wheel usually gives small steps (about <code>1</code> per notch), a trackpad gives bigger, smoother numbers. <code>0</code> when there was no scrolling.",
         "<b>Görgetés:</b> a <code>GetScrollY()</code> pozitív, ha felfelé görgetsz (amerre egy weboldal a teteje felé mozdul), és negatív, ha lefelé. Az irány a macOS „Természetes görgetés” beállítását követi. Egérgörgő általában kis lépéseket ad (bevágásonként kb. <code>1</code>), a trackpad nagyobb, egyenletesebb számokat. Ha nem volt görgetés, <code>0</code>."),
    ])

    d.h2("text-input", "Text input", "Szövegbevitel")
    d.p("For names, chat or a console, use the typed text instead of single keys. It follows the user’s keyboard layout, so accented letters work too. Control keys like <kbd>Enter</kbd>, <kbd>Backspace</kbd> or the arrows are not part of the text, check them with <code>IsKeyPressed</code>.",
        "Névhez, chathez vagy konzolhoz ne egyes gombokat figyelj, hanem a begépelt szöveget. Ez a felhasználó billentyűzetkiosztását követi, így az ékezetes betűk is működnek. A vezérlőgombok, például az <kbd>Enter</kbd>, a <kbd>Backspace</kbd> vagy a nyilak, nincsenek benne a szövegben, ezeket az <code>IsKeyPressed</code>-del figyeld.")
    d.code("""std::string name;

while (!window.ShouldClose()) {
    window.PollEvents();

    name += GetTextPressed();
    if (IsKeyPressedRepeat(Key::Backspace)) PopUtf8(name);
    if (IsKeyPressed(Key::Enter)) name.clear();

    BeginDraw();
    DrawText(name + "_", {20.0f, 100.0f}, 32.0f, Color(255, 255, 255));
    EndDraw();
}""")
    d.table(*H_FUNC, [
        ["<code>GetTextPressed()</code>", ("All text typed in this frame, as a UTF-8 string", "Az ebben a képkockában begépelt szöveg UTF-8 stringként")],
        ["<code>GetCharPressed()</code>", ("The next typed character as a Unicode code point, or <code>0</code> if there is none", "A következő begépelt karakter Unicode kódpontként, vagy <code>0</code>, ha nincs több")],
        ["<code>AppendUtf8(text, codepoint)</code>", ("Add a code point to a string", "Kódpont hozzáfűzése egy stringhez")],
        ["<code>PopUtf8(text)</code>", ("Remove the last character (not just the last byte)", "Az utolsó karakter törlése (nem csak az utolsó bájté)")],
        ["<code>Utf8Length(text)</code>", ("Number of characters. <code>text.size()</code> counts bytes, and <code>á</code> is 2 bytes.", "A karakterek száma. A <code>text.size()</code> bájtokat számol, és az <code>á</code> 2 bájt.")],
    ])
    d.note(
        f'<strong>Note</strong><p>Text input accepts every character, but the <a href="{link("drawing")}#text">built-in font</a> can only draw English and Hungarian letters. Other characters (<code>ä</code>, <code>ñ</code>, Cyrillic, emoji) are drawn as <code>?</code>.</p>',
        f'<strong>Megjegyzés</strong><p>A szövegbevitel minden karaktert elfogad, de a <a href="{link("drawing")}#text">beépített betűtípus</a> csak az angol és a magyar betűket tudja kirajzolni. A többi karakter (<code>ä</code>, <code>ñ</code>, cirill, emoji) <code>?</code> jelként jelenik meg.</p>')


def page_sound(d, link):
    d.h2("basics", "Playing sounds", "Hangok lejátszása")
    d.p("MacEngine can load WAV, MP3, AIFF and M4A files. A sound is loaded fully into memory, so it is ready to play right away.",
        "A MacEngine WAV, MP3, AIFF és M4A fájlokat tud betölteni. A hang teljesen bekerül a memóriába, így azonnal lejátszható.")
    d.code("""Sound jump = LoadSound("jump.wav");
SetSoundVolume(jump, 0.5f);

while (!window.ShouldClose()) {
    window.PollEvents();

    if (IsKeyPressed(Key::Space)) PlaySound(jump);

    BeginDraw();
    EndDraw();
}

UnloadSound(jump);""")
    d.p("Each <code>PlaySound</code> call starts a new playback, so the same sound can overlap with itself, for example when shooting quickly. Up to 64 sounds can play at the same time. If all 64 are busy, the next <code>PlaySound</code> stops the playback that would end soonest and uses its place. Paused sounds keep their place.",
        "Minden <code>PlaySound</code> hívás új lejátszást indít, így ugyanaz a hang önmagára is rászólhat, például gyors lövöldözésnél. Egyszerre legfeljebb 64 hang szólhat. Ha mind a 64 foglalt, a következő <code>PlaySound</code> leállítja azt a lejátszást, amelyik a leghamarabb véget érne, és annak a helyét használja. A szüneteltetett hangok megtartják a helyüket.")

    d.h2("functions", "Functions", "Függvények")
    d.table(*H_FUNC, [
        ["<code>LoadSound(path)</code>", ("Load a sound file. If it fails, <code>sound.id</code> is <code>0</code>.", "Hangfájl betöltése. Ha nem sikerül, a <code>sound.id</code> <code>0</code> lesz.")],
        ["<code>UnloadSound(sound)</code>", ("Free the sound", "A hang felszabadítása")],
        ["<code>PlaySound(sound)</code>", ("Play the sound", "A hang lejátszása")],
        ["<code>StopSound(sound)</code>", ("Stop every playback of this sound", "A hang minden lejátszásának leállítása")],
        ["<code>PauseSound(sound)</code>, <code>ResumeSound(sound)</code>", ("Pause every playback of this sound, and continue them", "A hang minden lejátszásának szüneteltetése és folytatása")],
        ["<code>IsSoundPlaying(sound)</code>", ("Whether the sound can be heard right now. <code>false</code> while it is paused.", "Hallható-e éppen a hang. Szüneteltetés alatt <code>false</code>.")],
        ["<code>SetSoundVolume(sound, volume)</code>", ("Volume from <code>0.0</code> to <code>1.0</code>. Other values are clamped. It also changes playbacks that are already running.", "Hangerő <code>0.0</code> és <code>1.0</code> között. A tartományon kívüli értékek a határra kerülnek. A már szóló lejátszásokra is hat.")],
        ["<code>StopAllSounds()</code>", ("Stop everything", "Minden hang leállítása")],
    ])
    d.p("<code>sound.length</code> is the length of the sound in seconds.",
        "A <code>sound.length</code> a hang hossza másodpercben.")

    d.h2("music", "Background music", "Háttérzene")
    d.p("There is no looping or streaming yet. For short music you can start it again when it ends:",
        "Ismétlés és streamelés még nincs. Rövid zenét újraindíthatsz, amikor véget ér:")
    d.code("""Sound music = LoadSound("music.mp3");
SetSoundVolume(music, 0.3f);
bool musicPaused = false;

while (!window.ShouldClose()) {
    window.PollEvents();

    if (IsKeyPressed(Key::M)) {
        musicPaused = !musicPaused;
        if (musicPaused) PauseSound(music);
        else ResumeSound(music);
    }

    if (!musicPaused && !IsSoundPlaying(music)) PlaySound(music);

    BeginDraw();
    EndDraw();
}""")
    d.p("<code>IsSoundPlaying</code> is also <code>false</code> while the music is paused. That is why the example remembers <code>musicPaused</code>: without it, the music would start a second time during the pause.",
        "Az <code>IsSoundPlaying</code> akkor is <code>false</code>, amikor a zene szünetel. Ezért jegyzi meg a példa a <code>musicPaused</code> értékét: enélkül a zene szünet közben másodszor is elindulna.")
    d.note(
        "<strong>Note</strong><p>Long music files use a lot of memory because they are loaded fully. Audio streaming is on the roadmap.</p>",
        "<strong>Megjegyzés</strong><p>A hosszú zenefájlok sok memóriát foglalnak, mert teljesen betöltődnek. A streamelés a tervek között van.</p>")


def page_camera(d, link):
    d.h2("basics", "Using a camera", "Kamera használata")
    d.p("A <code>Camera2D</code> lets you move, zoom and rotate the view of your world. Everything drawn between <code>BeginCamera()</code> and <code>EndCamera()</code> goes through the camera. Things drawn outside it, like the score, stay fixed on the screen.",
        "A <code>Camera2D</code>-vel mozgathatod, nagyíthatod és forgathatod a világ nézetét. Ami a <code>BeginCamera()</code> és az <code>EndCamera()</code> között van, az a kamerán keresztül rajzolódik ki. Ami kívül, például a pontszám, az a képernyőn marad egy helyben.")
    d.code("""Camera2D camera;
camera.zoom = 2.0f;

while (!window.ShouldClose()) {
    window.PollEvents();

    camera.offset = Vector2(GetWidth() / 2.0f, GetHeight() / 2.0f);
    camera.target = playerPos;

    BeginDraw();

    BeginCamera(camera);
    DrawRect(Rect(0.0f, 0.0f, 2000.0f, 2000.0f), Color(40, 60, 40));
    DrawCircle(playerPos, 16.0f, Color(255, 200, 0));
    EndCamera();

    DrawText("Score: 10", {20.0f, 20.0f}, 24.0f, Color(255, 255, 255));

    EndDraw();
}""")
    d.table(*H_MEMBER, [
        ["<code>target</code>", ("The point in the world the camera looks at", "A világ pontja, amire a kamera néz")],
        ["<code>offset</code>", ("Where <code>target</code> appears on the screen. Use the window center to keep the player in the middle. Set it every frame, so it stays right when the window is resized. Default: <code>(0, 0)</code>, the top-left corner.", "Hol jelenjen meg a <code>target</code> a képernyőn. Az ablak közepével a játékos középen marad. Minden képkockában állítsd be, így átméretezés után is jó marad. Alapérték: <code>(0, 0)</code>, a bal felső sarok.")],
        ["<code>zoom</code>", ("<code>1</code> is normal (default), <code>2</code> is twice as big, <code>0.5</code> is half. Keep it above <code>0</code>.", "Az <code>1</code> a normál (alapérték), a <code>2</code> kétszer akkora, a <code>0.5</code> fele akkora. Mindig legyen <code>0</code>-nál nagyobb.")],
        ["<code>rotation</code>", ("Rotation of the view in degrees, around <code>offset</code>. Positive values turn the world clockwise on the screen. Default: <code>0</code>.", "A nézet forgatása fokban, az <code>offset</code> körül. Pozitív értéknél a világ az óramutató járása szerint fordul el a képernyőn. Alapérték: <code>0</code>.")],
    ])

    d.h2("converting", "Screen and world positions", "Képernyő- és világkoordináták")
    d.p("The mouse position is on the screen. To know where the mouse is in your world (for example to click on an object), convert it:",
        "Az egér helye a képernyőn értendő. Ha tudni akarod, hol van az egér a világban (például egy objektumra kattintáshoz), alakítsd át:")
    d.code("""Vector2 mouseWorld = camera.ScreenToWorld(GetMousePos());
Vector2 enemyOnScreen = camera.WorldToScreen(enemyPos);""")
    d.p("<code>BeginCamera</code> must be called after <code>BeginDraw</code>, and every <code>BeginCamera</code> needs an <code>EndCamera</code>.",
        "A <code>BeginCamera</code>-t a <code>BeginDraw</code> után kell hívni, és minden <code>BeginCamera</code>-hoz kell egy <code>EndCamera</code>.")


def page_math(d, link):
    d.h2("vector2", "Vector2", "Vector2")
    d.p("A <code>Vector2</code> is a pair of numbers, <code>x</code> and <code>y</code>. It is used for positions, directions, speeds and sizes. You can write <code>Vector2(10.0f, 20.0f)</code> or just <code>{10.0f, 20.0f}</code> where a <code>Vector2</code> is expected.",
        "A <code>Vector2</code> egy számpár, <code>x</code> és <code>y</code>. Pozícióhoz, irányhoz, sebességhez és mérethez használod. Írhatod úgy is, hogy <code>Vector2(10.0f, 20.0f)</code>, vagy csak <code>{10.0f, 20.0f}</code>, ahol <code>Vector2</code> kell.")
    d.code("""Vector2 pos = Vector2(100.0f, 100.0f);
Vector2 velocity = Vector2(200.0f, 0.0f);

pos += velocity * GetDeltaTime();

Vector2 toMouse = (GetMousePos() - pos).normalized();
float distance = pos.distance(GetMousePos());""")
    d.p("Most operations come in two forms: one that changes the vector itself (<code>normalize()</code>) and one that leaves it alone and returns a new vector (<code>normalized()</code>). Angles are in degrees. Because <code>y</code> grows down on the screen, positive angles turn <b>clockwise</b>: <code>0</code> points right, <code>90</code> points down.",
        "A legtöbb műveletnek két változata van: az egyik magát a vektort változtatja meg (<code>normalize()</code>), a másik nem nyúl hozzá, hanem új vektort ad vissza (<code>normalized()</code>). A szögek fokban vannak. Mivel a képernyőn az <code>y</code> lefelé nő, a pozitív szög az <b>óramutató járása szerint</b> fordít: a <code>0</code> jobbra, a <code>90</code> lefelé mutat.")

    d.h3("vector2-operators", "Operators", "Műveleti jelek")
    d.table(["Operator", "What it does"], ["Művelet", "Mit csinál"], [
        ["<code>a + b</code>, <code>a - b</code>", ("Add or subtract two vectors", "Két vektor összeadása vagy kivonása")],
        ["<code>a * b</code>, <code>a / b</code>", ("Multiply or divide part by part: <code>(a.x * b.x, a.y * b.y)</code>", "Szorzás vagy osztás tagonként: <code>(a.x * b.x, a.y * b.y)</code>")],
        ["<code>v * 2.0f</code>, <code>v / 2.0f</code>, <code>v + 1.0f</code>, <code>v - 1.0f</code>", ("The number is used for both <code>x</code> and <code>y</code>", "A szám az <code>x</code>-re és az <code>y</code>-ra is vonatkozik")],
        ["<code>2.0f * v</code>, <code>2.0f / v</code>, <code>2.0f + v</code>, <code>2.0f - v</code>", ("The same with the number on the left. <code>2.0f - v</code> is <code>(2 - v.x, 2 - v.y)</code>.", "Ugyanez a számmal a bal oldalon. A <code>2.0f - v</code> eredménye <code>(2 - v.x, 2 - v.y)</code>.")],
        ["<code>-v</code>", ("The opposite direction: <code>(-v.x, -v.y)</code>", "Az ellenkező irány: <code>(-v.x, -v.y)</code>")],
        ["<code>+=</code>, <code>-=</code>, <code>*=</code>, <code>/=</code>", ("Change the vector, with another vector or a number", "A vektor módosítása másik vektorral vagy számmal")],
    ])

    d.h3("vector2-methods", "Methods", "Metódusok")
    d.table(*H_METHOD, [
        ["<code>Vector2()</code>, <code>Vector2(x, y)</code>", ("Make a vector. Without values it is <code>(0, 0)</code>.", "Vektor létrehozása. Értékek nélkül <code>(0, 0)</code>.")],
        ["<code>length()</code>", ("Length of the vector", "A vektor hossza")],
        ["<code>squaredLength()</code>", ("Length × length. Faster, good for comparing: <code>v.squaredLength() &lt; 100.0f</code> means shorter than 10.", "Hossz × hossz. Gyorsabb, összehasonlításra jó: a <code>v.squaredLength() &lt; 100.0f</code> azt jelenti, hogy rövidebb 10-nél.")],
        ["<code>distance(other)</code>", ("Distance to another point", "Távolság egy másik ponttól")],
        ["<code>squaredDistance(other)</code>", ("Distance × distance, faster for comparing", "Távolság × távolság, összehasonlításra gyorsabb")],
        ["<code>normalized()</code>", ("A new vector with the same direction and length 1. <code>(0, 0)</code> stays <code>(0, 0)</code>.", "Új vektor ugyanabba az irányba, 1 hosszal. A <code>(0, 0)</code>-ból <code>(0, 0)</code> marad.")],
        ["<code>normalize()</code>", ("The same, but changes this vector", "Ugyanez, de ezt a vektort változtatja meg")],
        ["<code>dot(other)</code>", ("Dot product: <code>x * other.x + y * other.y</code>. Positive if the two point roughly the same way, <code>0</code> if they are at a right angle, negative if they point away from each other.", "Skaláris szorzat: <code>x * other.x + y * other.y</code>. Pozitív, ha a kettő nagyjából egy irányba mutat, <code>0</code>, ha merőlegesek, negatív, ha ellentétes irányba néznek.")],
        ["<code>cross(other)</code>", ("A number: <code>x * other.y - y * other.x</code>. Positive if <code>other</code> is clockwise from this vector on the screen, negative if counterclockwise.", "Egy szám: <code>x * other.y - y * other.x</code>. Pozitív, ha az <code>other</code> a képernyőn az óramutató járása szerint van ettől a vektortól, negatív, ha ellentétesen.")],
        ["<code>lerp(other, t)</code>", ("A point between this and <code>other</code>. <code>t = 0</code> gives this vector, <code>t = 1</code> gives <code>other</code>, <code>0.5</code> the middle.", "Egy pont e vektor és az <code>other</code> között. A <code>t = 0</code> ezt a vektort adja, a <code>t = 1</code> az <code>other</code>-t, a <code>0.5</code> a közepet.")],
        ["<code>rotated(degrees)</code>", ("A new vector turned around <code>(0, 0)</code>, clockwise on the screen", "Új vektor a <code>(0, 0)</code> körül elforgatva, a képernyőn az óramutató járása szerint")],
        ["<code>rotate(degrees)</code>", ("The same, but changes this vector", "Ugyanez, de ezt a vektort változtatja meg")],
        ["<code>angle()</code>", ("Direction in degrees, from <code>-180</code> to <code>180</code>. <code>0</code> is right, <code>90</code> is down, <code>-90</code> is up.", "Az irány fokban, <code>-180</code> és <code>180</code> között. A <code>0</code> jobbra, a <code>90</code> lefelé, a <code>-90</code> felfelé.")],
        ["<code>perpendicular()</code>", ("<code>(-y, x)</code>: the same vector turned 90 degrees clockwise on the screen", "<code>(-y, x)</code>: ugyanez a vektor 90 fokkal elforgatva, a képernyőn az óramutató járása szerint")],
        ["<code>add(other)</code>, <code>subtract(other)</code>", ("Change this vector, like <code>+=</code> and <code>-=</code> with a vector", "Ezt a vektort módosítja, mint a <code>+=</code> és a <code>-=</code> vektorral")],
        ["<code>scale(other)</code>, <code>divide(other)</code>", ("Change this vector, like <code>*=</code> and <code>/=</code> with a vector (part by part)", "Ezt a vektort módosítja, mint a <code>*=</code> és a <code>/=</code> vektorral (tagonként)")],
        ["<code>negate()</code>", ("Turn this vector to the opposite direction, like <code>v = -v</code>", "Ezt a vektort ellenkező irányba fordítja, mint a <code>v = -v</code>")],
        ["<code>added(other)</code>, <code>subtracted(other)</code>, <code>scaled(other)</code>, <code>divided(other)</code>", ("Return a new vector, like <code>+ - * /</code> with a vector", "Új vektort adnak vissza, mint a <code>+ - * /</code> vektorral")],
        ["<code>negated()</code>", ("Return the opposite vector, like <code>-v</code>", "Az ellentétes vektort adja vissza, mint a <code>-v</code>")],
        ["<code>equal(other)</code>", ("Whether <code>x</code> and <code>y</code> are exactly the same", "Pontosan egyezik-e az <code>x</code> és az <code>y</code>")],
        ["<code>equalX(other)</code>, <code>equalY(other)</code>", ("Compare only <code>x</code>, or only <code>y</code>, exactly", "Csak az <code>x</code>-et, vagy csak az <code>y</code>-t hasonlítja össze, pontos egyezésre")],
        ["<code>set(x, y)</code>", ("Set both values", "Mindkét érték beállítása")],
        ["<code>copy()</code>", ("Return a copy (the same as <code>Vector2 b = a;</code>)", "Másolatot ad vissza (ugyanaz, mint a <code>Vector2 b = a;</code>)")],
        ["<code>toString()</code>", ("Text for printing, like <code>x: 1.000000, y: 2.000000</code>", "Szöveg kiíráshoz, például <code>x: 1.000000, y: 2.000000</code>")],
    ])
    d.note(
        "<strong>Comparing floats</strong><p><code>equal</code> checks for exactly the same numbers. After calculations, values are often a tiny bit off (<code>0.30000001</code> instead of <code>0.3</code>). To check if two points are close, use <code>a.distance(b) &lt; 0.01f</code>.</p>",
        "<strong>Tizedes számok összehasonlítása</strong><p>Az <code>equal</code> pontosan egyező számokat keres. Számolás után az értékek gyakran egy kicsit eltérnek (<code>0.3</code> helyett <code>0.30000001</code>). Ha azt akarod tudni, hogy két pont közel van-e egymáshoz, használd ezt: <code>a.distance(b) &lt; 0.01f</code>.</p>",
        "tip")

    d.h2("rect", "Rect", "Rect")
    d.p("A <code>Rect</code> is a rectangle: a position (top-left corner) and a size. It is used for drawing rectangles and for simple collision checks.",
        "A <code>Rect</code> egy téglalap: egy pozíció (a bal felső sarok) és egy méret. Téglalapok rajzolásához és egyszerű ütközésvizsgálathoz használod.")
    d.code("""Rect paddle = Rect(20.0f, 250.0f, 20.0f, 100.0f);
Rect ball = Rect(ballPos, 16.0f, 16.0f);

if (paddle.intersects(ball) && ballSpeed.x < 0.0f) ballSpeed.x = -ballSpeed.x;

paddle.setY(GetMouseY() - paddle.height / 2.0f);""")
    d.p("The paddle is on the left, so the ball only bounces back if it moves to the left (<code>ballSpeed.x &lt; 0</code>). Without this check the ball can get stuck: if it still overlaps the paddle in the next frame, its direction would flip back again and again.",
        "Az ütő a bal oldalon van, ezért a labda csak akkor pattan vissza, ha balra mozog (<code>ballSpeed.x &lt; 0</code>). Enélkül a labda beragadhat: ha a következő képkockában még mindig átfedi az ütőt, az iránya újra és újra visszafordulna.")
    d.table(*H_METHOD, [
        ["<code>Rect()</code>", ("A rectangle at <code>(0, 0)</code> with size <code>0 × 0</code>", "Téglalap a <code>(0, 0)</code> pontban, <code>0 × 0</code> mérettel")],
        ["<code>Rect(x, y, width, height)</code>, <code>Rect(pos, width, height)</code>", ("A rectangle with its top-left corner at <code>(x, y)</code> or <code>pos</code>", "Téglalap, aminek a bal felső sarka az <code>(x, y)</code> vagy a <code>pos</code> pontban van")],
        ["<code>left()</code>, <code>right()</code>", ("<code>x</code> of the left and the right edge", "A bal és a jobb szél <code>x</code> értéke")],
        ["<code>top()</code>, <code>bottom()</code>", ("<code>y</code> of the top and the bottom edge", "A felső és az alsó szél <code>y</code> értéke")],
        ["<code>center()</code>", ("Center point", "Középpont")],
        ["<code>contains(point)</code>", ("Whether a point is inside. A point exactly on the edge does not count.", "Benne van-e egy pont. A pont pontosan a szélén nem számít bele.")],
        ["<code>intersects(other)</code>", ("Whether two rectangles overlap. Rectangles that only touch at an edge do not count.", "Átfedi-e egymást két téglalap. Ha csak a szélük ér össze, az nem számít.")],
        ["<code>getX()</code>, <code>getY()</code>", ("Position of the top-left corner", "A bal felső sarok helye")],
        ["<code>getPos()</code>", ("Top-left corner as a <code>Vector2</code>", "A bal felső sarok <code>Vector2</code>-ként")],
        ["<code>getWidth()</code>, <code>getHeight()</code>", ("Size", "Méret")],
        ["<code>setX(x)</code>, <code>setY(y)</code>", ("Move the rectangle", "A téglalap mozgatása")],
        ["<code>setPos(x, y)</code>, <code>setPos(pos)</code>", ("Move the top-left corner", "A bal felső sarok áthelyezése")],
        ["<code>setWidth(width)</code>, <code>setHeight(height)</code>", ("Change the size, the top-left corner stays", "A méret módosítása, a bal felső sarok marad")],
        ["<code>setSize(width, height)</code>", ("Change both sizes", "Mindkét méret módosítása")],
    ])
    d.p("The <code>set…</code> methods return the rectangle, so they can be chained: <code>r.setX(10.0f).setY(20.0f)</code>. You can also use the fields <code>pos</code>, <code>width</code> and <code>height</code> directly.",
        "A <code>set…</code> metódusok visszaadják a téglalapot, így láncolhatók: <code>r.setX(10.0f).setY(20.0f)</code>. A <code>pos</code>, <code>width</code> és <code>height</code> mezőket közvetlenül is használhatod.")


def page_faq(d, link):
    d.h2("install-build", "Installing and building", "Telepítés és fordítás")

    d.h3("blocked", "macOS says the installer “can’t be opened”", "A macOS azt írja, hogy a telepítő „nem nyitható meg”")
    d.p("The installer is not signed yet, so macOS blocks it the first time. Open <b>System Settings → Privacy &amp; Security</b>, scroll down, click <b>Open Anyway</b> next to the MacEngine message, then double-click the installer again.",
        "A telepítő még nincs aláírva, ezért a macOS elsőre letiltja. Nyisd meg a <b>Rendszerbeállítások → Adatvédelem és biztonság</b> részt, görgess le, kattints a MacEngine üzenet melletti <b>Megnyitás így is</b> (Open Anyway) gombra, majd indítsd újra a telepítőt.")

    d.h3("find-package", "CMake says it could not find MacEngine", "A CMake szerint nem található a MacEngine")
    d.p("If you see <code>Could not find a package configuration file provided by \"MacEngine\"</code>, CMake does not know where MacEngine is.",
        "Ha ezt látod: <code>Could not find a package configuration file provided by \"MacEngine\"</code>, akkor a CMake nem tudja, hol van a MacEngine.")
    d.ul([
        ("Installer or source build: check that <code>/usr/local/lib/cmake/MacEngine/</code> exists. If it does not, install again.",
         "Telepítő vagy forráskódos fordítás esetén: nézd meg, létezik-e a <code>/usr/local/lib/cmake/MacEngine/</code> mappa. Ha nem, telepítsd újra."),
        ("ZIP: tell CMake where you put the folder:", "ZIP esetén: add meg a CMake-nek, hova tetted a mappát:"),
    ])
    d.code(f"cmake -S . -B build -DCMAKE_PREFIX_PATH=/path/to/MacEngine-{VERSION}", "sh")
    d.p("If you changed something and CMake still fails, delete the <code>build</code> folder and run CMake again. CMake remembers old results.",
        "Ha változtattál valamit, és a CMake még mindig hibát ad, töröld a <code>build</code> mappát, és futtasd újra. A CMake megjegyzi a régi eredményeket.")

    d.h3("xcode", "Can I use Xcode or CLion?", "Használhatom az Xcode-ot vagy a CLiont?")
    d.p("Yes. CLion opens the folder with <code>CMakeLists.txt</code> directly. For Xcode, let CMake make a project:",
        "Igen. A CLion közvetlenül megnyitja a <code>CMakeLists.txt</code>-t tartalmazó mappát. Xcode-hoz a CMake készít projektet:")
    d.code("""cmake -G Xcode -S . -B build-xcode
open build-xcode/MyGame.xcodeproj""", "sh")

    d.h3("update", "How do I update to a new version?", "Hogyan frissítek új verzióra?")
    d.p("Run the new installer. It replaces the old MacEngine in <code>/usr/local</code>. Then delete your game’s <code>build</code> folder and build again.",
        "Futtasd az új telepítőt, ez lecseréli a régi MacEngine-t a <code>/usr/local</code> mappában. Utána töröld a játékod <code>build</code> mappáját, és fordítsd újra.")

    d.h2("running", "When the game runs", "Futás közben")

    d.h3("not-loading", "My texture or sound does not show up", "Nem jelenik meg a textúrám vagy nem szól a hangom")
    d.p("This is almost always the file path. A relative path like <code>\"player.png\"</code> is looked up from the folder you <b>start the program from</b>, not from the folder of <code>main.cpp</code>.",
        "Ez szinte mindig az útvonal miatt van. Egy relatív útvonalat, például a <code>\"player.png\"</code>-t, abból a mappából keres a program, <b>ahonnan elindítod</b>, nem a <code>main.cpp</code> mappájából.")
    d.p("If you run <code>./build/MyGame</code> from your project folder, <code>player.png</code> must be in the project folder. Look at the terminal: MacEngine prints a <code>LoadTexture</code> message when a file cannot be found.",
        "Ha a projekt mappájából futtatod a <code>./build/MyGame</code>-et, akkor a <code>player.png</code>-nek a projekt mappájában kell lennie. Nézd meg a terminált: ha egy fájl nem található, a MacEngine kiír egy <code>LoadTexture</code> üzenetet.")
    d.p("You can also check it in code: a texture or sound that failed to load has <code>id == 0</code>.",
        "Kódból is ellenőrizheted: a sikertelenül betöltött textúra vagy hang <code>id</code>-je <code>0</code>.")
    d.code("""Texture player = LoadTexture("player.png");
if (player.id == 0) {
    std::cout << "player.png not found" << std::endl;
}""")

    d.h3("speed", "The game is faster on one Mac than on another", "Az egyik Macen gyorsabb a játék, mint a másikon")
    d.p(f'Multiply every movement by <code>GetDeltaTime()</code>. A 120&nbsp;Hz display runs twice as many frames as a 60&nbsp;Hz one, so a fixed step per frame moves twice as fast. See <a href="{link("window")}#time">Time and FPS</a>.',
        f'Minden mozgást szorozz meg a <code>GetDeltaTime()</code> értékével. Egy 120&nbsp;Hz-es kijelzőn kétszer annyi képkocka fut le, mint egy 60&nbsp;Hz-esen, így a képkockánként fix lépés kétszer olyan gyors. Lásd: <a href="{link("window")}#time">Idő és FPS</a>.')

    d.h3("pixelated", "Why do scaled images look pixelated?", "Miért pixelesek a felnagyított képek?")
    d.p("MacEngine draws textures with nearest-neighbor filtering. This keeps pixel art sharp, but large photos look blocky when scaled. A choice between nearest and smooth (linear) filtering is on the roadmap.",
        "A MacEngine „legközelebbi szomszéd” szűréssel rajzolja a textúrákat. Ettől a pixel art éles marad, de a felnagyított fotók kockásak lesznek. A választható szűrés (éles vagy elmosott) a tervek között van.")

    d.h3("characters", "Some letters show up wrong", "Néhány betű rosszul jelenik meg")
    d.p("The built-in font has the English alphabet, numbers, punctuation and the Hungarian accented letters (á, é, í, ó, ö, ő, ú, ü, ű and their capitals). Other characters, like ä, ñ, Cyrillic letters or emoji, are not in the font yet.",
        "A beépített betűtípusban az angol ábécé, a számok, az írásjelek és a magyar ékezetes betűk vannak (á, é, í, ó, ö, ő, ú, ü, ű és a nagybetűik). Más karakterek, például az ä, az ñ, a cirill betűk vagy az emojik még nincsenek benne.")

    d.h2("general", "General", "Általános")

    d.h3("windows", "Does MacEngine work on Windows or Linux?", "Működik a MacEngine Windowson vagy Linuxon?")
    d.p("Not yet. Work on Windows support with an OpenGL renderer has started, it comes in 0.4. The name stays MacEngine. Linux may come later.",
        "Még nem. A Windows támogatás OpenGL rendererrel már elkezdődött, a 0.4-es verzióban jön. A név marad MacEngine. A Linux később jöhet.")
    d.p(d.T('Parts marked with {badge} use features that only macOS has. They may work differently or be missing on other systems.',
            'A {badge} jelölésű részek olyan dolgokat használnak, amik csak macOS-en vannak. Más rendszeren máshogy működhetnek, vagy hiányozhatnak.').replace("{badge}", platform_badge(d.lang)),
        None)

    d.h3("gamepad", "Is there gamepad support?", "Van kontroller támogatás?")
    d.p("Not yet. It is on the roadmap.", "Még nincs, de a tervek között van.")

    d.h3("license", "Can I use MacEngine in my own (or commercial) game?", "Használhatom a MacEngine-t a saját (akár pénzes) játékomban?")
    d.p(f'Yes. MacEngine uses the <a href="{REPO}/blob/main/LICENSE">zlib license</a>: you can use it for anything, also commercially. You don’t have to share your code. Just don’t claim that you wrote MacEngine.',
        f'Igen. A MacEngine a <a href="{REPO}/blob/main/LICENSE">zlib licencet</a> használja: bármire felhasználhatod, pénzes játékban is. A kódodat nem kell megosztanod. Csak ne állítsd, hogy a MacEngine-t te írtad.')

    d.h3("bug", "I found a bug or have an idea", "Hibát találtam, vagy van egy ötletem")
    d.p(f'Please <a href="{ISSUES}">open an issue on GitHub</a>. A short program that shows the problem helps a lot.',
        f'<a href="{ISSUES}">Nyiss egy issue-t a GitHubon</a>. Sokat segít, ha egy rövid programot is mellékelsz, ami megmutatja a hibát.')


API_KINDS = {
    "fn": ("Function", "Függvény"),
    "type": ("Type", "Típus"),
    "method": ("Method", "Metódus"),
    "enum": ("Enum", "Felsorolás"),
    "member": ("Member", "Tag"),
}

# (name, kind, page, anchor, C++ signature). Keep it in sync with the public headers.
API_ENTRIES = [
    ("Window", "type", "window", "create", "class Window"),
    ("Window::Window", "method", "window", "create", "Window(int width, int height, const std::string& title)"),
    ("Window::Get", "method", "window", "settings", "static Window& Get()"),
    ("Window::ShouldClose", "method", "window", "create", "bool ShouldClose() const"),
    ("Window::PollEvents", "method", "window", "create", "void PollEvents()"),
    ("Window::SetBackgroundColor", "method", "window", "settings", "void SetBackgroundColor(const Color& color)"),
    ("Window::SetResizable", "method", "window", "settings", "void SetResizable(bool resizable)"),
    ("Window::SetClosable", "method", "window", "settings", "void SetClosable(bool closable)"),
    ("Window::SetMiniaturizable", "method", "window", "settings", "void SetMiniaturizable(bool miniaturizable)"),
    ("Window::IsResizable", "method", "window", "settings", "bool IsResizable() const"),
    ("Window::IsClosable", "method", "window", "settings", "bool IsClosable() const"),
    ("Window::IsMiniaturizable", "method", "window", "settings", "bool IsMiniaturizable() const"),
    ("Window::GetWindowWidth", "method", "window", "settings", "int GetWindowWidth() const"),
    ("Window::GetWindowHeight", "method", "window", "settings", "int GetWindowHeight() const"),
    ("Window::SetIcon", "method", "window", "settings", "bool SetIcon(const std::string filepath)"),
    ("GetWidth", "fn", "window", "settings", "int GetWidth()"),
    ("GetHeight", "fn", "window", "settings", "int GetHeight()"),
    ("SetClearColor", "fn", "window", "settings", "void SetClearColor(const Color& color)"),
    ("menuSection", "fn", "window", "menubar", "MenuData menuSection(std::string title)"),
    ("menuItem", "fn", "window", "menubar", "MenuItemData menuItem(std::string title)"),
    ("MenuData::Item", "method", "window", "menubar", "MenuData& Item(MenuItemData item)"),
    ("MenuData::Separator", "method", "window", "menubar", "MenuData& Separator()"),
    ("MenuData::registerMenu", "method", "window", "menubar", "MenuData& registerMenu()"),
    ("MenuItemData::shortcut", "method", "window", "menubar", "MenuItemData& shortcut(std::string shortcut)"),
    ("MenuItemData::onClick", "method", "window", "menubar", "MenuItemData& onClick(std::function<void()> func)"),
    ("BuildMenubar", "fn", "window", "menubar", "void BuildMenubar()"),
    ("GetDeltaTime", "fn", "window", "time", "float GetDeltaTime()"),
    ("GetFPS", "fn", "window", "time", "int GetFPS()"),
    ("SetTargetFps", "fn", "window", "time", "void SetTargetFps(int fps)"),
    ("GetTargetFps", "fn", "window", "time", "int GetTargetFps()"),
    ("DrawFPS", "fn", "window", "time", "void DrawFPS(Vector2 position)"),
    ("SetAntialiasing", "fn", "window", "antialiasing", "void SetAntialiasing(int samples)"),
    ("GetAntialiasing", "fn", "window", "antialiasing", "int GetAntialiasing()"),
    ("DisplayMetrics", "type", "window", "screen", "DisplayMetrics (global object)"),
    ("DisplayMetrics.GetWidth", "method", "window", "screen", "static int GetWidth()"),
    ("DisplayMetrics.GetHeight", "method", "window", "screen", "static int GetHeight()"),
    ("DisplayMetrics.GetVisibleWidth", "method", "window", "screen", "static int GetVisibleWidth()"),
    ("DisplayMetrics.GetVisibleHeight", "method", "window", "screen", "static int GetVisibleHeight()"),
    ("DisplayMetrics.GetScaleFactor", "method", "window", "screen", "static float GetScaleFactor()"),
    ("DisplayMetrics.GetDisplayHz", "method", "window", "screen", "static float GetDisplayHz()"),
    ("DisplayMetrics.GetDisplayID", "method", "window", "screen", "static std::string GetDisplayID()"),
    ("DisplayMetrics.isHDRSupported", "method", "window", "screen", "static bool isHDRSupported()"),
    ("BeginDraw", "fn", "drawing", "frame", "void BeginDraw()"),
    ("EndDraw", "fn", "drawing", "frame", "void EndDraw()"),
    ("Present", "fn", "drawing", "frame", "void Present()"),
    ("Color", "type", "drawing", "colors", "struct Color { float red, green, blue, alpha; }"),
    ("Color::Color", "method", "drawing", "colors", "Color(uint8_t red, uint8_t green, uint8_t blue, uint8_t alpha = 255)"),
    ("DrawRect", "fn", "drawing", "shapes", "void DrawRect(const Rect& rect, const Color& color)"),
    ("DrawRectLines", "fn", "drawing", "shapes", "void DrawRectLines(const Rect& rect, const Color& color, int thickness = 1)"),
    ("DrawCircle", "fn", "drawing", "shapes", "void DrawCircle(Vector2 center, float radius, const Color& color)"),
    ("DrawSemicircle", "fn", "drawing", "shapes", "void DrawSemicircle(Vector2 center, float radius, float rotate, const Color& color)"),
    ("DrawLine", "fn", "drawing", "shapes", "void DrawLine(Vector2 from, Vector2 to, const Color& color, int thickness = 1)"),
    ("DrawRoundedLine", "fn", "drawing", "shapes", "void DrawRoundedLine(Vector2 from, Vector2 to, const Color& color, int thickness = 1)"),
    ("DrawPolygon", "fn", "drawing", "shapes", "void DrawPolygon(Vector2 center, float size, int vertices, const Color& color)"),
    ("Texture", "type", "drawing", "textures", "struct Texture { uint32_t id; int width; int height; }"),
    ("LoadTexture", "fn", "drawing", "textures", "Texture LoadTexture(const char* path)"),
    ("LoadTextureFromPixels", "fn", "drawing", "textures", "Texture LoadTextureFromPixels(const uint8_t* rgba, int width, int height)"),
    ("UnloadTexture", "fn", "drawing", "textures", "void UnloadTexture(Texture& texture)"),
    ("DrawTexture", "fn", "drawing", "textures", "void DrawTexture(const Texture& texture, Vector2 position, const Color& color)"),
    ("DrawTextureEx", "fn", "drawing", "textures", "void DrawTextureEx(const Texture& texture, Vector2 position, float rotation, float scale, const Color& color)"),
    ("DrawTexturePro", "fn", "drawing", "texture-pro", "void DrawTexturePro(const Texture& texture, Rect source, Rect dest, Vector2 origin, float rotation, const Color& color)"),
    ("Font", "type", "drawing", "text", "struct Font { Texture texture; int glyphWidth, glyphHeight, columns; std::vector<uint32_t> extraGlyphs; }"),
    ("DrawText", "fn", "drawing", "text", "void DrawText(const std::string& text, Vector2 position, float fontSize, const Color& color)"),
    ("DrawTextEx", "fn", "drawing", "text", "void DrawTextEx(const Font& font, const std::string& text, Vector2 position, float fontSize, float spacing, const Color& color)"),
    ("MeasureText", "fn", "drawing", "text", "Vector2 MeasureText(const std::string& text, float fontSize)"),
    ("MeasureTextEx", "fn", "drawing", "text", "Vector2 MeasureTextEx(const Font& font, const std::string& text, float fontSize, float spacing)"),
    ("GetDefaultFont", "fn", "drawing", "text", "const Font& GetDefaultFont()"),
    ("Sprite", "type", "sprites", "sprite", "struct Sprite"),
    ("Sprite::Sprite", "method", "sprites", "sprite", "Sprite(Texture texture) · Sprite(const SpriteSheet& sheet, int row, int column)"),
    ("Sprite::width / height", "member", "sprites", "sprite", "float width, height"),
    ("Sprite::angle", "member", "sprites", "sprite", "float angle"),
    ("Sprite::origin", "member", "sprites", "sprite", "Vector2 origin"),
    ("Sprite::tint", "member", "sprites", "sprite", "Color tint"),
    ("Sprite::flipX / flipY", "member", "sprites", "sprite", "bool flipX, flipY"),
    ("Sprite::texture", "member", "sprites", "sprite", "Texture texture"),
    ("Sprite::source", "member", "sprites", "sprite", "Rect source"),
    ("Sprite::draw", "method", "sprites", "sprite", "virtual void draw(Vector2 position) const"),
    ("Sprite::setScale", "method", "sprites", "sprite", "void setScale(float scale)"),
    ("Sprite::resetSize", "method", "sprites", "sprite", "void resetSize()"),
    ("Sprite::lookAt", "method", "sprites", "sprite", "void lookAt(Vector2 position, Vector2 target, float offset = 0.0f)"),
    ("Sprite::getBounds", "method", "sprites", "sprite", "Rect getBounds(Vector2 position) const"),
    ("SpriteSheet", "type", "sprites", "sprite-sheet", "struct SpriteSheet { Texture texture; int rows; int columns; }"),
    ("SpriteSheet::SpriteSheet", "method", "sprites", "sprite-sheet", "SpriteSheet(Texture texture, int rows, int columns)"),
    ("SpriteSheet::cellWidth", "method", "sprites", "sprite-sheet", "float cellWidth() const"),
    ("SpriteSheet::cellHeight", "method", "sprites", "sprite-sheet", "float cellHeight() const"),
    ("SpriteSheet::getCell", "method", "sprites", "sprite-sheet", "Rect getCell(int row, int column) const"),
    ("AnimatedSprite", "type", "sprites", "animated-sprite", "struct AnimatedSprite : Sprite"),
    ("AnimatedSprite::AnimatedSprite", "method", "sprites", "animated-sprite", "AnimatedSprite(const SpriteSheet& sheet)"),
    ("AnimationClip", "type", "sprites", "animated-sprite", "struct AnimationClip { std::string name; int row; int frameCount; float fps; bool loop; }"),
    ("AnimatedSprite::addClip", "method", "sprites", "animated-sprite", "void addClip(const std::string& name, int row, int frameCount, float fps, bool loop = true)"),
    ("AnimatedSprite::play", "method", "sprites", "animated-sprite", "void play(const std::string& name)"),
    ("AnimatedSprite::update", "method", "sprites", "animated-sprite", "void update()"),
    ("AnimatedSprite::stop", "method", "sprites", "animated-sprite", "void stop()"),
    ("AnimatedSprite::pause", "method", "sprites", "animated-sprite", "void pause()"),
    ("AnimatedSprite::resume", "method", "sprites", "animated-sprite", "void resume()"),
    ("AnimatedSprite::isPlaying", "method", "sprites", "animated-sprite", "bool isPlaying() const"),
    ("AnimatedSprite::isFinished", "method", "sprites", "animated-sprite", "bool isFinished() const"),
    ("AnimatedSprite::setFrame", "method", "sprites", "animated-sprite", "void setFrame(int frame)"),
    ("AnimatedSprite::speed", "member", "sprites", "animated-sprite", "float speed = 1.0f"),
    ("AnimatedSprite::loopCount", "member", "sprites", "animated-sprite", "int loopCount"),
    ("AnimatedSprite::currentClip / currentFrame", "member", "sprites", "animated-sprite", "int currentClip = -1, currentFrame = 0"),
    ("AnimatedSprite::clips / sheet", "member", "sprites", "animated-sprite", "std::vector<AnimationClip> clips; SpriteSheet sheet"),
    ("IsKeyDown", "fn", "input", "keyboard", "bool IsKeyDown(Key key)"),
    ("IsKeyPressed", "fn", "input", "keyboard", "bool IsKeyPressed(Key key)"),
    ("IsKeyReleased", "fn", "input", "keyboard", "bool IsKeyReleased(Key key)"),
    ("IsKeyPressedRepeat", "fn", "input", "keyboard", "bool IsKeyPressedRepeat(Key key)"),
    ("IsPhysicalKeyDown", "fn", "input", "keyboard", "bool IsPhysicalKeyDown(Key key)"),
    ("IsPhysicalKeyPressed", "fn", "input", "keyboard", "bool IsPhysicalKeyPressed(Key key)"),
    ("IsPhysicalKeyReleased", "fn", "input", "keyboard", "bool IsPhysicalKeyReleased(Key key)"),
    ("Key", "enum", "input", "keys", "enum class Key"),
    ("MouseButton", "enum", "input", "mouse", "enum class MouseButton { Left, Right, Middle }"),
    ("IsMouseButtonDown", "fn", "input", "mouse", "bool IsMouseButtonDown(MouseButton button)"),
    ("IsMouseButtonPressed", "fn", "input", "mouse", "bool IsMouseButtonPressed(MouseButton button)"),
    ("IsMouseButtonReleased", "fn", "input", "mouse", "bool IsMouseButtonReleased(MouseButton button)"),
    ("GetMousePos", "fn", "input", "mouse", "Vector2 GetMousePos()"),
    ("GetMouseX", "fn", "input", "mouse", "float GetMouseX()"),
    ("GetMouseY", "fn", "input", "mouse", "float GetMouseY()"),
    ("GetMouseDeltaX", "fn", "input", "mouse", "float GetMouseDeltaX()"),
    ("GetMouseDeltaY", "fn", "input", "mouse", "float GetMouseDeltaY()"),
    ("GetScrollX", "fn", "input", "mouse", "float GetScrollX()"),
    ("GetScrollY", "fn", "input", "mouse", "float GetScrollY()"),
    ("GetTextPressed", "fn", "input", "text-input", "std::string GetTextPressed()"),
    ("GetCharPressed", "fn", "input", "text-input", "uint32_t GetCharPressed()"),
    ("AppendUtf8", "fn", "input", "text-input", "void AppendUtf8(std::string& text, uint32_t codepoint)"),
    ("PopUtf8", "fn", "input", "text-input", "void PopUtf8(std::string& text)"),
    ("Utf8Length", "fn", "input", "text-input", "int Utf8Length(const std::string& text)"),
    ("Sound", "type", "sound", "basics", "struct Sound { uint32_t id; float length; }"),
    ("LoadSound", "fn", "sound", "functions", "Sound LoadSound(const char* path)"),
    ("UnloadSound", "fn", "sound", "functions", "void UnloadSound(Sound sound)"),
    ("PlaySound", "fn", "sound", "functions", "void PlaySound(Sound sound)"),
    ("StopSound", "fn", "sound", "functions", "void StopSound(Sound sound)"),
    ("PauseSound", "fn", "sound", "functions", "void PauseSound(Sound sound)"),
    ("ResumeSound", "fn", "sound", "functions", "void ResumeSound(Sound sound)"),
    ("IsSoundPlaying", "fn", "sound", "functions", "bool IsSoundPlaying(Sound sound)"),
    ("SetSoundVolume", "fn", "sound", "functions", "void SetSoundVolume(Sound sound, float volume)"),
    ("StopAllSounds", "fn", "sound", "functions", "void StopAllSounds()"),
    ("Camera2D", "type", "camera", "basics", "struct Camera2D { Vector2 target; Vector2 offset; float rotation = 0; float zoom = 1; }"),
    ("Camera2D::ScreenToWorld", "method", "camera", "converting", "Vector2 ScreenToWorld(Vector2 position) const"),
    ("Camera2D::WorldToScreen", "method", "camera", "converting", "Vector2 WorldToScreen(Vector2 position) const"),
    ("BeginCamera", "fn", "camera", "basics", "void BeginCamera(const Camera2D& camera)"),
    ("EndCamera", "fn", "camera", "basics", "void EndCamera()"),
    ("Vector2", "type", "math", "vector2", "struct Vector2 { float x; float y; }"),
    ("Vector2::Vector2", "method", "math", "vector2-methods", "Vector2() · Vector2(float x, float y)"),
    ("Vector2 operators", "method", "math", "vector2-operators", "+ - * / += -= *= /= with Vector2 or float, unary -"),
    ("Vector2::length", "method", "math", "vector2-methods", "float length() const"),
    ("Vector2::squaredLength", "method", "math", "vector2-methods", "float squaredLength() const"),
    ("Vector2::distance", "method", "math", "vector2-methods", "float distance(Vector2 other) const"),
    ("Vector2::squaredDistance", "method", "math", "vector2-methods", "float squaredDistance(Vector2 other) const"),
    ("Vector2::normalized", "method", "math", "vector2-methods", "Vector2 normalized() const"),
    ("Vector2::normalize", "method", "math", "vector2-methods", "Vector2& normalize()"),
    ("Vector2::dot", "method", "math", "vector2-methods", "float dot(Vector2 other) const"),
    ("Vector2::cross", "method", "math", "vector2-methods", "float cross(Vector2 other) const"),
    ("Vector2::lerp", "method", "math", "vector2-methods", "Vector2 lerp(Vector2 other, float t) const"),
    ("Vector2::rotate", "method", "math", "vector2-methods", "Vector2& rotate(float degrees)"),
    ("Vector2::rotated", "method", "math", "vector2-methods", "Vector2 rotated(float degrees) const"),
    ("Vector2::angle", "method", "math", "vector2-methods", "float angle() const"),
    ("Vector2::perpendicular", "method", "math", "vector2-methods", "Vector2 perpendicular() const"),
    ("Vector2::add", "method", "math", "vector2-methods", "Vector2& add(Vector2 other)"),
    ("Vector2::subtract", "method", "math", "vector2-methods", "Vector2& subtract(Vector2 other)"),
    ("Vector2::scale", "method", "math", "vector2-methods", "Vector2& scale(Vector2 other)"),
    ("Vector2::divide", "method", "math", "vector2-methods", "Vector2& divide(Vector2 other)"),
    ("Vector2::negate", "method", "math", "vector2-methods", "Vector2& negate()"),
    ("Vector2::added", "method", "math", "vector2-methods", "Vector2 added(Vector2 other) const"),
    ("Vector2::subtracted", "method", "math", "vector2-methods", "Vector2 subtracted(Vector2 other) const"),
    ("Vector2::scaled", "method", "math", "vector2-methods", "Vector2 scaled(Vector2 other) const"),
    ("Vector2::divided", "method", "math", "vector2-methods", "Vector2 divided(Vector2 other) const"),
    ("Vector2::negated", "method", "math", "vector2-methods", "Vector2 negated() const"),
    ("Vector2::equal", "method", "math", "vector2-methods", "bool equal(Vector2 other) const"),
    ("Vector2::equalX", "method", "math", "vector2-methods", "bool equalX(Vector2 other) const"),
    ("Vector2::equalY", "method", "math", "vector2-methods", "bool equalY(Vector2 other) const"),
    ("Vector2::set", "method", "math", "vector2-methods", "void set(float x, float y)"),
    ("Vector2::copy", "method", "math", "vector2-methods", "Vector2 copy() const"),
    ("Vector2::toString", "method", "math", "vector2-methods", "std::string toString() const"),
    ("Rect", "type", "math", "rect", "struct Rect { Vector2 pos; float width; float height; }"),
    ("Rect::Rect", "method", "math", "rect", "Rect() · Rect(float x, float y, float width, float height) · Rect(Vector2 pos, float width, float height)"),
    ("Rect::left", "method", "math", "rect", "float left() const"),
    ("Rect::right", "method", "math", "rect", "float right() const"),
    ("Rect::top", "method", "math", "rect", "float top() const"),
    ("Rect::bottom", "method", "math", "rect", "float bottom() const"),
    ("Rect::center", "method", "math", "rect", "Vector2 center() const"),
    ("Rect::contains", "method", "math", "rect", "bool contains(Vector2 point) const"),
    ("Rect::intersects", "method", "math", "rect", "bool intersects(const Rect& other) const"),
    ("Rect::getX", "method", "math", "rect", "float getX() const"),
    ("Rect::getY", "method", "math", "rect", "float getY() const"),
    ("Rect::getPos", "method", "math", "rect", "const Vector2& getPos() const"),
    ("Rect::getWidth", "method", "math", "rect", "float getWidth() const"),
    ("Rect::getHeight", "method", "math", "rect", "float getHeight() const"),
    ("Rect::setX", "method", "math", "rect", "Rect& setX(float x)"),
    ("Rect::setY", "method", "math", "rect", "Rect& setY(float y)"),
    ("Rect::setPos", "method", "math", "rect", "Rect& setPos(float x, float y) · Rect& setPos(Vector2 pos)"),
    ("Rect::setWidth", "method", "math", "rect", "Rect& setWidth(float width)"),
    ("Rect::setHeight", "method", "math", "rect", "Rect& setHeight(float height)"),
    ("Rect::setSize", "method", "math", "rect", "Rect& setSize(float width, float height)"),
]


def page_api(d, link):
    titles = {slug: (en, hu) for slug, en, hu in DOC_PAGES}
    label = d.T("Filter, e.g. Draw or Sound", "Szűrés, pl. Draw vagy Sound")
    d.raw(f'<div class="api-filter"><input type="search" id="api-filter" placeholder="{label}" aria-label="{label}" autocomplete="off" spellcheck="false"><span id="api-count"></span></div>')
    d.h2("all", "All functions and types", "Az összes függvény és típus")
    rows = []
    for name, kind, slug, anchor, sig in sorted(API_ENTRIES, key=lambda e: e[0].lower()):
        badge = platform_badge(d.lang) if name in MAC_ONLY_API or name.startswith(("DisplayMetrics", "MenuData", "MenuItemData")) else ""
        rows.append([f'<a href="{link(slug)}#{anchor}"><code>{html.escape(name)}</code></a>{badge}'
                     f'<code class="api-sig">{html.escape(sig)}</code>',
                     API_KINDS[kind], titles[slug]])
    d.parts.append('<div id="api-table">')
    d.table(["Name", "Kind", "Topic"], ["Név", "Fajta", "Téma"], rows)
    d.parts.append('</div>')
    d.p('<span id="api-empty" hidden>' + d.T("Nothing matches. Try the search in the header.", "Nincs találat. Próbáld a fejlécben lévő keresést.") + '</span>', None)


PAGE_FUNCS = {
    "getting-started": page_getting_started,
    "window": page_window,
    "drawing": page_drawing,
    "sprites": page_sprites,
    "input": page_input,
    "sound": page_sound,
    "camera": page_camera,
    "math": page_math,
    "api": page_api,
    "faq": page_faq,
}

PAGE_INTROS = {
    "getting-started": ("Install MacEngine and build your first program in a few minutes.",
                        "Telepítsd a MacEngine-t, és fordítsd le az első programodat pár perc alatt."),
    "window": ("Open a window, run the main loop, add menus and control the frame rate.",
               "Ablak megnyitása, a fő ciklus, menük és a képkockasebesség."),
    "drawing": ("Shapes, colors, textures and text.", "Alakzatok, színek, textúrák és szöveg."),
    "sprites": ("Sprites, sprite sheets and animated sprites with named clips.",
                "Sprite-ok, sprite sheetek és animált sprite-ok elnevezett klipekkel."),
    "input": ("Keyboard, mouse and text input.", "Billentyűzet, egér és szövegbevitel."),
    "sound": ("Load and play sound effects.", "Hangeffektek betöltése és lejátszása."),
    "camera": ("Move, zoom and rotate the view of your world.", "A világ nézetének mozgatása, nagyítása és forgatása."),
    "math": ("The two small types you use everywhere: points and rectangles.",
             "A két kis típus, amit mindenhol használsz: pontok és téglalapok."),
    "api": ("Every function and type in one list, with a link to where it is explained.",
            "Az összes függvény és típus egy listában, linkkel oda, ahol el van magyarázva."),
    "faq": ("Answers to the most common questions and problems.",
            "Válaszok a leggyakoribb kérdésekre és problémákra."),
}

PAGE_ICONS = {
    "getting-started": "download", "window": "window", "drawing": "shapes", "sprites": "sprite",
    "input": "input", "sound": "sound", "camera": "camera", "math": "math",
    "api": "list", "faq": "help",
}

MAIN_CPP = """#include <MacEngine/MacEngine.h>

using namespace Engine;

int main() {
    Window window = Window(800, 600, "My Game");

    Vector2 pos = Vector2(400.0f, 300.0f);

    while (!window.ShouldClose()) {
        window.PollEvents();

        if (IsPhysicalKeyDown(Key::A)) pos.x -= 300.0f * GetDeltaTime();
        if (IsPhysicalKeyDown(Key::D)) pos.x += 300.0f * GetDeltaTime();

        BeginDraw();
        DrawCircle(pos, 30.0f, Color(255, 200, 0, 255));
        DrawText("Move with A / D", {20.0f, 20.0f}, 24.0f, Color(255, 255, 255, 255));
        EndDraw();
    }

    return 0;
}"""

# ---------------------------------------------------------------- SEO

import datetime
import json

BUILD_DATE = datetime.date.today().isoformat()
AUTHOR = "xGetrey"
GOOGLE_VERIFICATION = "googlef754e6638500c77a.html"

SEO = {
    "home": (
        "MacEngine – 2D game framework for macOS in C++",
        "MacEngine – 2D játékkeretrendszer macOS-re, C++-ban",
        "Free, open-source 2D game framework for macOS. Make games in C++ with simple functions for drawing, sprites, input and sound, rendered with Metal.",
        "Ingyenes, nyílt forráskódú 2D játékkeretrendszer macOS-re. Készíts játékot C++-ban egyszerű függvényekkel: rajzolás, sprite-ok, bemenet, hang.",
    ),
    "docs": (
        "MacEngine documentation – C++ 2D game framework for macOS",
        "MacEngine dokumentáció – C++ 2D játékkeretrendszer macOS-re",
        "Learn MacEngine step by step: window, drawing, sprites, animation, keyboard and mouse input, sound, 2D camera and math, with C++ examples.",
        "Tanuld meg a MacEngine-t lépésről lépésre: ablak, rajzolás, sprite-ok, animáció, bemenet, hang, 2D kamera és matek, C++ példákkal.",
    ),
    "getting-started": (
        "Getting started with MacEngine: install and build your first game",
        "MacEngine első lépések: telepítés és az első játékod",
        "Install MacEngine on macOS with the installer, ZIP or from source, set up CMake and build your first C++ game window in a few minutes.",
        "Telepítsd a MacEngine-t macOS-re telepítővel, ZIP-ből vagy forráskódból, állítsd be a CMake-et, és fordítsd le az első C++ játékablakodat.",
    ),
    "window": (
        "Window, main loop, menu bar and FPS – MacEngine docs",
        "Ablak, fő ciklus, menüsor és FPS – MacEngine dokumentáció",
        "Create a window, run the game loop, add native macOS menus with shortcuts, use delta time, limit the frame rate and set antialiasing in MacEngine.",
        "Ablak létrehozása, játékciklus, macOS menük gyorsbillentyűkkel, delta time, képkockasebesség és élsimítás a MacEngine-ben.",
    ),
    "drawing": (
        "Drawing shapes, textures and text in C++ – MacEngine docs",
        "Alakzatok, textúrák és szöveg rajzolása C++-ban – MacEngine",
        "Draw rectangles, circles, lines and polygons, load PNG and JPG textures, and draw UTF-8 text with the built-in font in MacEngine.",
        "Téglalapok, körök, vonalak és sokszögek, PNG és JPG textúrák, valamint UTF-8 szöveg a beépített betűtípussal a MacEngine-ben.",
    ),
    "sprites": (
        "Sprites, sprite sheets and animation in C++ – MacEngine docs",
        "Sprite-ok, sprite sheetek és animáció C++-ban – MacEngine",
        "Use sprites with rotation, tint and flipping, cut sprite sheets into frames and play animated sprites with named clips in MacEngine.",
        "Sprite-ok forgatással, színezéssel és tükrözéssel, sprite sheetek képkockákra bontása és animált sprite-ok elnevezett klipekkel.",
    ),
    "input": (
        "Keyboard, mouse and text input in C++ – MacEngine docs",
        "Billentyűzet, egér és szövegbevitel C++-ban – MacEngine",
        "Read keys by label or physical position, mouse buttons, movement and scroll, and UTF-8 text input with accented letters in MacEngine.",
        "Billentyűk felirat vagy fizikai hely szerint, egérgombok, mozgás és görgetés, valamint UTF-8 szövegbevitel ékezetes betűkkel.",
    ),
    "sound": (
        "Playing sound effects in C++ – MacEngine docs",
        "Hangeffektek lejátszása C++-ban – MacEngine dokumentáció",
        "Load and play WAV, MP3, AIFF and M4A sound effects, pause, stop and change the volume in your MacEngine game.",
        "WAV, MP3, AIFF és M4A hangeffektek betöltése és lejátszása, szüneteltetés, leállítás és hangerő a MacEngine-ben.",
    ),
    "camera": (
        "2D camera: follow, zoom and rotate – MacEngine docs",
        "2D kamera: követés, nagyítás, forgatás – MacEngine",
        "Use Camera2D to follow the player, zoom and rotate the world, and convert between screen and world coordinates in MacEngine.",
        "A Camera2D-vel követheted a játékost, nagyíthatod és forgathatod a világot, és átválthatsz képernyő- és világkoordináták között.",
    ),
    "math": (
        "Vector2 and Rect: vectors and collisions – MacEngine docs",
        "Vector2 és Rect: vektorok és ütközés – MacEngine dokumentáció",
        "Vector2 for positions, directions and speeds, and Rect for rectangles and simple collision checks in MacEngine C++ games.",
        "Vector2 pozíciókhoz, irányokhoz és sebességhez, Rect téglalapokhoz és egyszerű ütközésvizsgálathoz a MacEngine-ben.",
    ),
    "api": (
        "MacEngine API reference: all functions and types",
        "MacEngine API-lista: az összes függvény és típus",
        "Every MacEngine function, type and method in one searchable list, with links to the documentation that explains it.",
        "Az összes MacEngine függvény, típus és metódus egy kereshető listában, linkkel a magyarázathoz.",
    ),
    "faq": (
        "MacEngine FAQ: installing, CMake and common problems",
        "MacEngine GYIK: telepítés, CMake és gyakori hibák",
        "Answers to common MacEngine questions: blocked installer, CMake can’t find MacEngine, textures not loading, Windows support and license.",
        "Válaszok a gyakori kérdésekre: letiltott telepítő, a CMake nem találja a MacEngine-t, nem töltődik a textúra, Windows és licenc.",
    ),
    "examples": (
        "MacEngine examples: Pong, sprites and camera in C++",
        "MacEngine példák: Pong, sprite-ok és kamera C++-ban",
        "Complete, commented C++ example games for MacEngine: Pong, bouncing balls, an animated character, a camera world and a name input.",
        "Teljes, kommentezett C++ példajátékok a MacEngine-hez: Pong, pattogó labdák, animált karakter, kamerás világ és névbeírás.",
    ),
    "changelog": (
        "MacEngine changelog and release notes",
        "MacEngine újdonságok és kiadási jegyzetek",
        "What is new in every MacEngine release: sprites and animation in 0.3, sound and text input in 0.2, and the first release 0.1.",
        "Mi újság az egyes MacEngine kiadásokban: sprite-ok és animáció a 0.3-ban, hang és szövegbevitel a 0.2-ben, és az első kiadás.",
    ),
}

ALL_SLUGS = ["home", "docs"] + [s for s, _, _ in DOC_PAGES] + ["examples", "changelog"]


def clean_path(path):
    """docs/window.html -> docs/window, hu/index.html -> hu/. GitHub Pages serves
    window.html for /docs/window and index.html for a folder."""
    if path.endswith("index.html"):
        return path[: -len("index.html")]
    if path.endswith(".html"):
        return path[: -len(".html")]
    return path


def abs_url(lang, slug):
    return SITE_URL + clean_path(page_path(lang, slug))


def seo_for(lang, slug):
    t_en, t_hu, d_en, d_hu = SEO[slug]
    return tr(lang, t_en, t_hu), tr(lang, d_en, d_hu)


def short_title(lang, slug):
    for s, en, hu in DOC_PAGES:
        if s == slug:
            return tr(lang, en, hu)
    names = {"home": ("MacEngine", "MacEngine"), "docs": ("Docs", "Dokumentáció"),
             "examples": ("Examples", "Példák"), "changelog": ("What’s new", "Újdonságok")}
    return tr(lang, *names[slug])


def breadcrumb(lang, slug):
    items = [("MacEngine", abs_url(lang, "home"))]
    if slug in PAGE_FUNCS:
        items.append((short_title(lang, "docs"), abs_url(lang, "docs")))
    if slug != "home":
        items.append((short_title(lang, slug), abs_url(lang, slug)))
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(items)
        ],
    }


def faq_entities(body):
    m = re.search(r'<main[^>]*>(.*)</main>', body, re.S)
    main_html = m.group(1) if m else body
    parts = re.split(r'(<h3 id="[^"]+">.*?</h3>)', main_html, flags=re.S)
    out = []
    for i in range(1, len(parts), 2):
        question = strip_tags(parts[i])
        answer_html = re.split(r"<h2", parts[i + 1])[0]
        answer = strip_tags(answer_html)
        if question and answer:
            out.append({"@type": "Question", "name": question,
                        "acceptedAnswer": {"@type": "Answer", "text": answer}})
    return out


def jsonld(lang, slug, title, description, body):
    T = make_T(lang)
    url = abs_url(lang, slug)
    in_lang = lang
    website = {
        "@type": "WebSite",
        "@id": SITE_URL + "#website",
        "name": "MacEngine",
        "url": SITE_URL,
        "inLanguage": LANGS,
        "potentialAction": {
            "@type": "SearchAction",
            "target": {"@type": "EntryPoint", "urlTemplate": abs_url(lang, "docs") + "?q={search_term_string}"},
            "query-input": "required name=search_term_string",
        },
    }
    software = {
        "@type": "SoftwareApplication",
        "@id": SITE_URL + "#software",
        "name": "MacEngine",
        "applicationCategory": "DeveloperApplication",
        "applicationSubCategory": "Game engine",
        "operatingSystem": "macOS 13 or later",
        "softwareVersion": VERSION,
        "description": SEO["home"][2],
        "url": SITE_URL,
        "downloadUrl": RELEASE,
        "image": f"{SITE_URL}assets/img/og-en.png",
        "license": REPO + "/blob/main/LICENSE",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "author": {"@type": "Person", "name": AUTHOR, "url": "https://github.com/" + AUTHOR},
    }
    source = {
        "@type": "SoftwareSourceCode",
        "name": "MacEngine",
        "codeRepository": REPO,
        "programmingLanguage": ["C++", "Objective-C++", "Metal"],
        "runtimePlatform": "macOS",
        "license": REPO + "/blob/main/LICENSE",
    }
    graph = [website]
    if slug == "home":
        graph += [software, source]
    else:
        page_type = "FAQPage" if slug == "faq" else ("CollectionPage" if slug in ("docs", "examples") else "TechArticle")
        page = {
            "@type": page_type,
            "@id": url + "#page",
            "url": url,
            "name": title,
            "headline": title,
            "description": description,
            "inLanguage": in_lang,
            "isPartOf": {"@id": SITE_URL + "#website"},
            "about": {"@id": SITE_URL + "#software"},
            "dateModified": BUILD_DATE,
            "author": {"@type": "Person", "name": AUTHOR},
            "image": f"{SITE_URL}assets/img/og-{lang}.png",
        }
        if slug == "faq":
            page["mainEntity"] = faq_entities(body)
            for k in ("headline", "author", "image", "dateModified"):
                page.pop(k)
        if slug == "examples":
            page["hasPart"] = [{
                "@type": "SoftwareSourceCode",
                "name": T(*ex["title"]),
                "programmingLanguage": "C++",
                "codeSampleType": "full solution",
                "url": url + "#" + ex["id"],
                "targetProduct": {"@id": SITE_URL + "#software"},
            } for ex in EXAMPLES]
        graph += [page, breadcrumb(lang, slug)]
    data = {"@context": "https://schema.org", "@graph": graph}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def build_sitemap():
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for slug in ALL_SLUGS:
        for lang in LANGS:
            prio = "1.0" if slug == "home" else ("0.8" if slug in ("docs", "getting-started", "examples") else "0.6")
            lines.append("  <url>")
            lines.append(f"    <loc>{abs_url(lang, slug)}</loc>")
            lines.append(f"    <lastmod>{BUILD_DATE}</lastmod>")
            lines.append(f"    <priority>{prio}</priority>")
            for alt in LANGS:
                lines.append(f'    <xhtml:link rel="alternate" hreflang="{alt}" href="{abs_url(alt, slug)}"/>')
            lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{abs_url("en", slug)}"/>')
            lines.append("  </url>")
    lines.append("</urlset>")
    return "sitemap.xml", "\n".join(lines) + "\n"


def build_robots():
    return "robots.txt", f"""User-agent: *
Allow: /
Disallow: /_build/

Sitemap: {SITE_URL}sitemap.xml
"""


def build_manifest():
    data = {
        "name": "MacEngine",
        "short_name": "MacEngine",
        "description": SEO["home"][2],
        "start_url": "./",
        "display": "browser",
        "background_color": "#0a0d1b",
        "theme_color": "#0a0d1b",
        "icons": [
            {"src": "assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"},
        ],
    }
    return "site.webmanifest", json.dumps(data, indent=2) + "\n"


def build_llms():
    lines = ["# MacEngine", "",
             "> " + SEO["home"][2], "",
             f"MacEngine {VERSION} is a C++20 library for macOS 13+ (Apple Silicon and Intel). Install it with the .pkg installer from GitHub releases, then use `find_package(MacEngine REQUIRED)` and link `MacEngine::MacEngine` in CMake. All functions live in the `Engine` namespace. License: zlib.",
             "", "## Docs", ""]
    for slug, en, _ in DOC_PAGES:
        lines.append(f"- [{en}]({abs_url('en', slug)}): {SEO[slug][2]}")
    lines += ["", "## Other", "",
              f"- [Examples]({abs_url('en', 'examples')}): {SEO['examples'][2]}",
              f"- [What's new]({abs_url('en', 'changelog')}): {SEO['changelog'][2]}",
              f"- [Source code]({REPO})",
              ] + [f"- [{LANG_NAMES[l]} version]({abs_url(l, 'home')})" for l in LANGS if l != "en"] + [""]
    return "llms.txt", "\n".join(lines)


# The demo videos have no sound. The captions track says so and describes
# what is on screen, for people who can't see the video or use captions.
VIDEO_CAPTIONS = {
    "pong": (10.5, "No sound. Pong made with MacEngine: two paddles hit a ball, the score is shown at the top.",
             "Nincs hang. MacEngine-nel készült Pong: két ütő üti a labdát, fent látszik az állás."),
    "sprites": (6.0, "No sound. Sprites in MacEngine 0.3: trees drawn with rotation, tint and flipping, a sprite sheet and animated characters.",
                "Nincs hang. Sprite-ok a MacEngine 0.3-ban: forgatott, színezett és tükrözött fák, egy sprite sheet és animált karakterek."),
}


# Pages whose biggest element at the top is a video: its poster image is preloaded.
TOP_VIDEO = {"sprites": "sprites", "examples": "pong"}


def video(name, w, h, alt, lang):
    label = LANG_NAMES[lang]
    return (f'<video src="{{ASSETS}}video/{name}.mp4" poster="{{ASSETS}}video/{name}.webp" width="{w}" height="{h}" '
            f'style="aspect-ratio: {w} / {h}" muted loop playsinline preload="none" data-autoplay aria-label="{html.escape(alt)}" title="{html.escape(alt)}">'
            f'<track kind="captions" src="{{ASSETS}}video/{name}.{lang}.vtt" srclang="{lang}" label="{label}"></video>')


def build_video_captions():
    files = []
    for name, (seconds, en, hu) in VIDEO_CAPTIONS.items():
        end = f"00:00:{seconds:06.3f}"
        for lang in LANGS:
            text = tr(lang, en, hu)
            files.append((f"assets/video/{name}.{lang}.vtt", f"WEBVTT\n\n00:00:00.000 --> {end}\n{text}\n"))
    return files


# ---------------------------------------------------------------- layout


def rel_prefix(path):
    depth = path.count("/")
    return "../" * depth


def page_path(lang, slug):
    base = "" if lang == "en" else f"{lang}/"
    if slug == "home":
        return base + "index.html"
    if slug == "docs":
        return base + "docs/index.html"
    if slug in ("examples", "changelog"):
        return base + f"{slug}.html"
    return base + f"docs/{slug}.html"


def href(from_path, to_path):
    prefix = rel_prefix(from_path)
    return (prefix + clean_path(to_path)) or "./"


CURRENT_ATTR = ' aria-current="true"'


def layout(lang, slug, path, title, description, body, active):
    T = make_T(lang)
    A = rel_prefix(path) + "assets/"
    home = href(path, page_path(lang, "home"))
    docs = href(path, page_path(lang, "docs"))
    start = href(path, page_path(lang, "getting-started"))
    lang_items = "".join(
        f'<li><a href="{href(path, page_path(l, slug))}" hreflang="{l}" lang="{l}" title="{LANG_NAMES[l]}"'
        f'{" aria-current=\"true\"" if l == lang else ""}><span class="lang-code">{l.upper()}</span>{LANG_NAMES[l]}</a></li>'
        for l in LANGS)
    switch = (f'<details class="lang-menu"><summary aria-label="{T("Language", "Nyelv")}: {LANG_NAMES[lang]}" title="{T("Language", "Nyelv")}">'
              f'{icon("globe")}<span>{lang.upper()}</span>{icon("chevron")}</summary>'
              f'<ul class="lang-list">{lang_items}</ul></details>')
    ui = {
        "copy": T("Copy", "Másolás"), "copied": T("Copied", "Másolva"),
        "types": {"page": T("Page", "Oldal"), "section": T("Topic", "Téma"), "api": T("API", "Függvény"),
                  "example": T("Example", "Példa"), "faq": T("FAQ", "GYIK"), "release": T("Release", "Kiadás")},
        "groups": [T("Exact match", "Pontos találat"), T("Topics", "Témák"), T("More results", "További találatok")],
        "try": T("Try: ", "Próbáld ki: "),
        "suggestions": T("position|collision|animation|load image|sound|text|mouse|keyboard|camera|Vector2|DrawText|install",
                         "pozíció|ütközés|animáció|kép betöltése|hang|szöveg|egér|billentyű|kamera|Vector2|DrawText|telepítés").split("|"),
        "themeDark": T("Switch to dark mode", "Váltás sötét módra"), "themeLight": T("Switch to light mode", "Váltás világos módra"),
    }
    ui_json = json.dumps(ui, ensure_ascii=False).replace("</", "<\\/")

    def cur(name):
        return ' aria-current="page"' if active == name else ""

    root = rel_prefix(path)
    body = body.replace("{ASSETS}", A).replace("{ROOT}", root)
    if slug in SEO:
        title, description = seo_for(lang, slug)
    og_type = "website" if slug in ("home", "docs", "examples") else "article"
    preload = ""
    if slug in TOP_VIDEO:
        preload = f'\n<link rel="preload" as="image" href="{A}video/{TOP_VIDEO[slug]}.webp" fetchpriority="high">'
    canonical = abs_url(lang, slug) if slug in SEO else None
    alternates = ""
    if canonical:
        alternates = (f'<link rel="canonical" href="{canonical}">\n'
                      + "".join(f'<link rel="alternate" hreflang="{l}" href="{abs_url(l, slug)}">\n' for l in LANGS)
                      + f'<link rel="alternate" hreflang="x-default" href="{abs_url("en", slug)}">\n'
                      f'<meta property="og:url" content="{canonical}">\n'
                      + jsonld(lang, slug, title, description, body))
    examples = href(path, page_path(lang, "examples"))
    changelog = href(path, page_path(lang, "changelog"))
    return f"""<!DOCTYPE html>
<html lang="{lang}" data-root="{root}" data-lang-root="{root}{'' if lang == 'en' else lang + '/'}" data-search-index="{A}js/search-{lang}.js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="author" content="{AUTHOR}">
<meta name="theme-color" content="#0a0d1b">
<meta name="color-scheme" content="dark light">
<script>if(/\\.html$/.test(location.pathname)&&location.protocol!=="file:")history.replaceState(null,"",location.pathname.replace(/(index)?\\.html$/,"")+location.search+location.hash)</script>
<script>try{{if(localStorage.getItem("theme")==="light"){{document.documentElement.setAttribute("data-theme","light");document.querySelector('meta[name="theme-color"]').content="#f6f7fb"}}}}catch(e){{}}</script>
<meta property="og:site_name" content="MacEngine">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="{LOCALES[lang]}">
{"".join(f'<meta property="og:locale:alternate" content="{LOCALES[l]}">' for l in LANGS if l != lang)}
<meta property="og:image" content="{SITE_URL}assets/img/og-{lang}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{T("MacEngine – 2D games on macOS, in C++", "MacEngine – 2D játékok macOS-re, C++-ban")}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(description)}">
<meta name="twitter:image" content="{SITE_URL}assets/img/og-{lang}.png">
{alternates}
<link rel="manifest" href="{root}site.webmanifest">{preload}
<link rel="icon" href="{root}favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" href="{A}img/favicon-96.png" sizes="96x96">
<link rel="icon" type="image/png" href="{A}img/icon-192.png" sizes="192x192">
<link rel="apple-touch-icon" href="{A}img/apple-touch-icon.png">
<link rel="stylesheet" href="{A}css/style.css">
<link rel="stylesheet" href="{A}css/mobile.css" media="(max-width: 1100px), (hover: none)">
</head>
<body>
<a class="skip-link" href="#main">{T("Skip to content", "Ugrás a tartalomra")}</a>
<header class="site-header">
  <div class="container">
    <a class="brand" href="{home}"><img src="{A}img/logo-56.webp" width="28" height="28" alt="">MacEngine <span class="version">v{VERSION}</span></a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="main-nav" aria-label="{T("Menu", "Menü")}">☰</button>
    <nav class="main-nav" id="main-nav" aria-label="{T("Main", "Fő")}">
      <a href="{docs}"{cur("docs")}>{T("Docs", "Dokumentáció")}</a>
      <a href="{examples}"{cur("examples")}>{T("Examples", "Példák")}</a>
      <a href="{changelog}"{cur("changelog")}>{T("What’s new", "Újdonságok")}</a>
      <a href="{RELEASE}">{T("Download", "Letöltés")}</a>
      <a href="{REPO}">GitHub</a>
      <button class="search-btn" type="button" aria-haspopup="dialog" aria-label="{T("Search", "Keresés")}">{icon("search")}<span>{T("Search", "Keresés")}</span><kbd>⌘K</kbd></button>
      <div class="header-tools">
        <button class="theme-btn" type="button" aria-label="{T("Switch to light mode", "Váltás világos módra")}" title="{T("Switch to light mode", "Váltás világos módra")}">{icon("sun")}{icon("moon")}</button>
        {switch}
      </div>
    </nav>
  </div>
</header>
{body}
<footer class="site-footer">
  <div class="container">
    <div>
      <p>MacEngine · {T("zlib license", "zlib licenc")}</p>
      <p>{T('Built-in font: <a href="https://github.com/dhepper/font8x8">font8x8</a> by Daniel Hepper (public domain)', 'Beépített betűtípus: <a href="https://github.com/dhepper/font8x8">font8x8</a>, Daniel Hepper (közkincs)')}</p>
    </div>
    <nav aria-label="{T("Footer", "Lábléc")}">
      <a href="{docs}">{T("Docs", "Dokumentáció")}</a>
      <a href="{examples}">{T("Examples", "Példák")}</a>
      <a href="{changelog}">{T("What’s new", "Újdonságok")}</a>
      <a href="{href(path, page_path(lang, "faq"))}">{T("FAQ", "GYIK")}</a>
      <a href="{ISSUES}">{T("Report a bug", "Hibajelentés")}</a>
      <a href="{REPO}">GitHub</a>
    </nav>
  </div>
</footer>
<div class="search-overlay" hidden>
  <div class="search-panel" role="dialog" aria-modal="true" aria-label="{T("Search", "Keresés")}">
    <div class="search-input-row">{icon("search")}<input type="search" class="search-input" placeholder="{T("Search the docs…", "Keresés a dokumentációban…")}" aria-label="{T("Search", "Keresés")}" autocomplete="off" spellcheck="false"><kbd>Esc</kbd><button class="search-close" type="button">{T("Close", "Bezárás")}</button></div>
    <ul class="search-results" role="listbox"></ul>
    <p class="search-empty" hidden>{T("No results.", "Nincs találat.")}</p>
    <p class="search-hint">{T("Type a function name or a topic, e.g. <code>DrawText</code> or “sound”.", "Írj be egy függvénynevet vagy témát, pl. <code>DrawText</code> vagy „hang”.")}</p>
  </div>
</div>
<script type="application/json" id="ui-strings">{ui_json}</script>
<script src="{A}js/main.js" defer></script>
</body>
</html>
"""


def sidebar(lang, path, current):
    T = make_T(lang)
    items = []
    for slug, en, hu in DOC_PAGES:
        c = ' aria-current="page"' if slug == current else ""
        badge = new_badge(lang) if slug in NEW_PAGES else ""
        items.append(f'<li><a href="{href(path, page_path(lang, slug))}"{c}>{T(en, hu)}{badge}</a></li>')
    options = "".join(
        f'<option value="{url}"{" selected" if v + ".0" == VERSION or v == VERSION else ""}>{v}{" " + T("(latest)", "(legújabb)") if i == 0 else ""}</option>'
        for i, (v, url) in enumerate(VERSIONS))
    version = f'<label class="version-select"><span>{T("Version", "Verzió")}</span><select aria-label="{T("Docs version", "Dokumentáció verziója")}">{options}</select></label>'
    current_title = next((T(en, hu) for s, en, hu in DOC_PAGES if s == current), T("Overview", "Áttekintés"))
    chevron = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
    toggle = (f'<button class="docs-nav-toggle" type="button" aria-expanded="false" aria-controls="docs-nav-panel">'
              f'<span>{T("Docs", "Dokumentáció")}:</span><strong>{current_title}</strong>{chevron}</button>')
    return (f'<aside class="docs-sidebar">{toggle}<div class="docs-nav-panel" id="docs-nav-panel">{version}'
            f'<nav aria-label="{T("Documentation", "Dokumentáció")}"><p class="nav-title">{T("Documentation", "Dokumentáció")}</p><ul>{"".join(items)}</ul></nav></div></aside>')


def build_doc(lang, slug, en_title, hu_title, index):
    T = make_T(lang)
    path = page_path(lang, slug)
    d = Doc(lang)
    link = (lambda s: href(path, page_path(lang, s)))
    PAGE_FUNCS[slug](d, link)
    title = T(en_title, hu_title)
    intro = T(*PAGE_INTROS[slug])

    toc_items = "".join(
        f'<li class="{"sub" if lvl == "h3" else ""}"><a href="#{i}">{t}</a></li>' for lvl, i, t in d.toc)
    toc = f'<aside class="docs-toc"><nav aria-label="{T("On this page", "Ezen az oldalon")}"><p class="nav-title">{T("On this page", "Ezen az oldalon")}</p><ul>{toc_items}</ul></nav></aside>'

    pager = []
    if index > 0:
        ps, pen, phu = DOC_PAGES[index - 1]
        pager.append(f'<a class="prev" href="{link(ps)}"><span>← {T("Previous", "Előző")}</span>{T(pen, phu)}</a>')
    if index < len(DOC_PAGES) - 1:
        ns, nen, nhu = DOC_PAGES[index + 1]
        pager.append(f'<a class="next" href="{link(ns)}"><span>{T("Next", "Következő")} →</span>{T(nen, nhu)}</a>')

    body = f"""<div class="docs-layout">
{sidebar(lang, path, slug)}
<main class="docs-content" id="main">
<div class="breadcrumb"><a href="{href(path, page_path(lang, "docs"))}">{T("Docs", "Dokumentáció")}</a> / {title}</div>
<h1>{title}{new_badge(lang) if slug in NEW_PAGES else ""}</h1>
<p class="intro">{intro}</p>
{"".join(d.parts)}
<nav class="pager" aria-label="{T("Pages", "Oldalak")}">{"".join(pager)}</nav>
</main>
{toc}
</div>"""
    active = "start" if slug == "getting-started" else "docs"
    return path, layout(lang, slug, path, f"{title} · MacEngine", intro, body, active)


def build_docs_index(lang):
    T = make_T(lang)
    path = page_path(lang, "docs")
    cards = []
    for slug, en, hu in DOC_PAGES:
        cards.append(f'''<a class="feature" href="{href(path, page_path(lang, slug))}">
<div class="feature-icon">{icon(PAGE_ICONS[slug])}</div>
<h3>{T(en, hu)}{new_badge(lang) if slug in NEW_PAGES else ""}</h3>
<p>{T(*PAGE_INTROS[slug])}</p></a>''')
    intro = T("Everything MacEngine can do, with examples. New here? Start with <a href=\"{}\">Getting started</a>.",
              "Minden, amit a MacEngine tud, példákkal. Most kezded? Az <a href=\"{}\">Első lépések</a> oldallal indulj.").format(
        href(path, page_path(lang, "getting-started")))
    body = f"""<div class="docs-layout no-toc">
{sidebar(lang, path, None)}
<main class="docs-content" id="main">
<h1>{T("Documentation", "Dokumentáció")}</h1>
<p class="intro">{intro}</p>
<h2 class="visually-hidden">{T("Topics", "Témák")}</h2>
<div class="docs-cards">{"".join(cards)}</div>
{note(T('<strong>Platform</strong><p>Parts marked with {badge} use features that only macOS has. Work on Windows support has started, it comes in 0.4.</p>', '<strong>Platform</strong><p>A {badge} jelölésű részek olyan dolgokat használnak, amik csak macOS-en vannak. A Windows támogatás már készül, a 0.4-ben jön.</p>').replace("{badge}", platform_badge(lang)))}
{note(T('<strong>Version</strong><p>These docs are for MacEngine ' + VERSION + '. The API may still change before 1.0.</p>', '<strong>Verzió</strong><p>Ez a dokumentáció a MacEngine ' + VERSION + ' verzióhoz készült. Az API az 1.0 előtt még változhat.</p>'))}
</main>
</div>"""
    return path, layout(lang, "docs", path, T("Documentation · MacEngine", "Dokumentáció · MacEngine"),
                        T("MacEngine documentation: window, drawing, sprites, input, sound, camera and math.",
                          "MacEngine dokumentáció: ablak, rajzolás, sprite-ok, bemenet, hang, kamera és matek."), body, "docs")


def build_home(lang):
    T = make_T(lang)
    path = page_path(lang, "home")
    L = (lambda s: href(path, page_path(lang, s)))

    features = [
        ("window", "window", ("Window &amp; menu bar", "Ablak és menüsor"),
         ("Resizable window, custom icon and native macOS menus with shortcuts.", "Átméretezhető ablak, saját ikon és macOS menük gyorsbillentyűkkel.")),
        ("shapes", "drawing", ("Shapes", "Alakzatok"),
         ("Rectangles, circles, lines and polygons with smooth MSAA edges.", "Téglalapok, körök, vonalak és sokszögek, MSAA élsimítással.")),
        ("image", "drawing", ("Textures &amp; text", "Textúrák és szöveg"),
         ("PNG and JPG images with rotation and scale. Built-in font with UTF-8.", "PNG és JPG képek forgatással és nagyítással. Beépített betűtípus UTF-8-cal.")),
        ("sprite", "sprites", ("Sprites &amp; animation", "Sprite-ok és animáció"),
         ("Sprite sheets and animated sprites with named clips, speed and looping.", "Sprite sheetek és animált sprite-ok elnevezett klipekkel, sebességgel, ismétléssel.")),
        ("input", "input", ("Input", "Bemenet"),
         ("Keys by label or by position, mouse, scroll and UTF-8 text input.", "Billentyűk felirat vagy hely szerint, egér, görgetés és UTF-8 szövegbevitel.")),
        ("sound", "sound", ("Sound", "Hang"),
         ("Play WAV, MP3, AIFF and M4A sound effects with volume control.", "WAV, MP3, AIFF és M4A hangeffektek hangerő-szabályzással.")),
        ("camera", "camera", ("2D camera", "2D kamera"),
         ("Follow the player, zoom and rotate the world with one struct.", "Kövesd a játékost, nagyíts és forgass egyetlen struktúrával.")),
        ("math", "math", ("Vector2 &amp; Rect", "Vector2 és Rect"),
         ("Vector math, distances, rotation and rectangle collision checks.", "Vektorműveletek, távolság, forgatás és téglalap-ütközés.")),
        ("time", "window", ("Time &amp; FPS", "Idő és FPS"),
         ("Delta time, FPS counter and a target frame rate.", "Delta time, FPS-számláló és célzott képkockasebesség.")),
    ]
    feat_html = "".join(f'''<a class="feature" href="{L(page)}">
<div class="feature-icon">{icon(ic)}</div>
<h3>{T(*title)}{new_badge(lang) if page in NEW_PAGES else ""}</h3>
<p>{T(*desc)}</p></a>''' for ic, page, title, desc in features)

    sprite_code = code("""AnimatedSprite player = AnimatedSprite(sheet);
player.addClip("idle", 0, 5, 5.0f);
player.addClip("run", 2, 5, 10.0f);

if (IsPhysicalKeyDown(Key::D)) player.play("run");
else player.play("idle");

player.update();
player.draw({400.0f, 300.0f});""")

    body = f"""<main id="main">
<section class="hero">
  <div class="container">
    <div>
      <a class="hero-badge" href="{L("changelog")}"><b>v{VERSION}</b> {T("Sprites &amp; animation are here", "Megérkeztek a sprite-ok és az animáció")} →</a>
      <h1>MacEngine<span class="line">{T("2D games on macOS, in C++.", "2D játékok macOS&#8209;re, C++&#8209;ban.")}</span></h1>
      <p class="lead">{T("A small game framework rendered with Metal. Open a window, draw, read input and play sounds with a handful of simple functions.", "Egy kis játékkeretrendszer Metal rendereléssel. Ablak, rajzolás, bemenet és hang, néhány egyszerű függvénnyel.")}</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="{RELEASE}">{icon("download")}{T("Download", "Letöltés")} {VERSION}</a>
        <a class="btn btn-secondary" href="{L("getting-started")}">{icon("book")}{T("Get started", "Első lépések")}</a>
        <a class="btn btn-secondary" href="{REPO}">{GITHUB_SVG}GitHub</a>
      </div>
      <p class="hero-meta">{T("macOS 13+ · Apple Silicon &amp; Intel · C++20 · zlib license", "macOS 13+ · Apple Silicon és Intel · C++20 · zlib licenc")}</p>
    </div>
    <img class="hero-icon" src="{{ASSETS}}img/icon-256.webp" srcset="{{ASSETS}}img/icon-128.webp 128w, {{ASSETS}}img/icon-256.webp 256w, {{ASSETS}}img/icon-512.webp 512w" sizes="(max-width: 380px) 96px, (max-width: 600px) 112px, (max-width: 900px) 132px, 220px" width="220" height="220" alt="{T("MacEngine logo", "MacEngine logó")}" fetchpriority="high">
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">{T("Simple by design", "Egyszerűre tervezve")}</span>
      <h2>{T("A whole game loop on one screen", "Egy teljes játékciklus egy képernyőn")}</h2>
      <p>{T("No scene graph, no editor, no boilerplate. You write a loop, MacEngine handles the window, Metal and input.", "Nincs jelenetgráf, nincs szerkesztő, nincs felesleges sallang. Te megírod a ciklust, a MacEngine intézi az ablakot, a Metalt és a bemenetet.")}</p>
    </div>
    <div class="split">
      {code(MAIN_CPP, "cpp", "main.cpp")}
      <figure class="media">
        {video("pong", 960, 666, T("Pong made with MacEngine", "MacEngine-nel készült Pong"), lang)}
        <figcaption>{T("Pong, made with MacEngine", "Pong, MacEngine-nel készítve")}</figcaption>
      </figure>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">{T("Features", "Funkciók")}</span>
      <h2>{T("What’s in the box", "Mi van benne")}</h2>
      <p>{T("Everything you need for a small 2D game, nothing you have to learn first.", "Minden, ami egy kis 2D játékhoz kell, és semmi, amit előbb hosszan tanulni kéne.")}</p>
    </div>
    <div class="features">{feat_html}</div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="split">
      <div>
        <div class="section-head" style="margin-bottom:24px">
          <span class="eyebrow">{T("New in 0.3", "Újdonság a 0.3-ban")}</span>
          <h2>{T("Sprites that animate themselves", "Sprite-ok, amik maguktól animálódnak")}</h2>
          <p>{T("Cut a sprite sheet into a grid, name each row as a clip and call <code>play()</code>. Tint, flip, rotate or point a sprite at the mouse with <code>lookAt()</code>.", "Oszd rácsra a sprite sheetet, nevezd el a sorokat klipként, és hívd meg a <code>play()</code>-t. Színezd, tükrözd, forgasd, vagy fordítsd az egér felé a <code>lookAt()</code>-tal.")}</p>
        </div>
        {sprite_code}
        <a href="{L("sprites")}">{T("Read the sprite docs →", "Tovább a sprite dokumentációhoz →")}</a>
      </div>
      <figure class="media">
        {video("sprites", 960, 616, T("Sprites, sprite sheets and animated sprites in MacEngine 0.3", "Sprite-ok, sprite sheetek és animált sprite-ok a MacEngine 0.3-ban"), lang)}
        <figcaption>{T("Sprites, sprite sheets and animated sprites", "Sprite-ok, sprite sheetek és animált sprite-ok")}</figcaption>
      </figure>
    </div>
  </div>
</section>

<section class="section" id="install">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">{T("Install", "Telepítés")}</span>
      <h2>{T("From download to a running window", "A letöltéstől a futó ablakig")}</h2>
    </div>
    <div class="steps">
      <div class="step">
        <h3>{T("Install", "Telepítsd")}</h3>
        <p>{T(f'Download <code>MacEngine-{VERSION}.pkg</code> from the <a href="{RELEASE}">latest release</a> and run it. A ZIP and a source build are also available.', f'Töltsd le a <code>MacEngine-{VERSION}.pkg</code> fájlt a <a href="{RELEASE}">legújabb kiadásból</a>, és futtasd. ZIP és forráskódos fordítás is van.')}</p>
      </div>
      <div class="step">
        <h3>{T("Link it", "Kösd be")}</h3>
        <p>{T("Add two lines to your <code>CMakeLists.txt</code>:", "Írj két sort a <code>CMakeLists.txt</code>-be:")}</p>
        {code('''find_package(MacEngine REQUIRED)
target_link_libraries(MyGame PRIVATE MacEngine::MacEngine)''', "cmake")}
      </div>
      <div class="step">
        <h3>{T("Build and run", "Fordítsd és futtasd")}</h3>
        {code('''cmake -S . -B build
cmake --build build
./build/MyGame''', "sh")}
      </div>
    </div>
    <p style="margin-top:20px"><a href="{L("getting-started")}">{T("Full installation guide →", "Részletes telepítési útmutató →")}</a></p>
  </div>
</section>

<section class="section" id="roadmap">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">{T("Roadmap", "Tervek")}</span>
      <h2>{T("Where MacEngine is going", "Merre tart a MacEngine")}</h2>
      <p>{T("Plans may change during development, and new features may be added.", "A tervek fejlesztés közben változhatnak, és új funkciók is jöhetnek.")}</p>
    </div>
    <ul class="roadmap">
      <li><span class="ver">0.1</span><p>{T("Window, shapes, textures, text, camera, keyboard and mouse input", "Ablak, alakzatok, textúrák, szöveg, kamera, billentyűzet és egér")}</p></li>
      <li><span class="ver">0.2</span><p>{T("Sound effects, text input", "Hangeffektek, szövegbevitel")}</p></li>
      <li class="current"><span class="ver">0.3</span><span class="tag now">{T("current", "jelenlegi")}</span><p>{T("Sprites, sprite sheets and animated sprites", "Sprite-ok, sprite sheetek és animált sprite-ok")}</p></li>
      <li class="started"><span class="ver">0.4</span><span class="tag started">{T("in progress", "elkezdve")}</span><p>{T("Windows support with an OpenGL renderer. The name stays MacEngine.", "Windows támogatás OpenGL rendererrel. A név marad MacEngine.")}</p></li>
      <li class="later"><span class="ver">{T("Later", "Később")}</span><p>{T("Gamepad support, texture filter choice (nearest / linear), tilemaps, a debug view for loaded textures, sounds and sprites, maybe Linux support and audio streaming", "Kontroller támogatás, textúraszűrés választása (nearest / linear), tilemapek, hibakereső nézet a betöltött textúrákhoz, hangokhoz és sprite-okhoz, talán Linux támogatás és hangstreamelés")}</p></li>
    </ul>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="cta">
      <div>
        <h2>{T("Ready to make something?", "Készen állsz, hogy csinálj valamit?")}</h2>
        <p>{T(f'Found a bug or have an idea? <a href="{ISSUES}">Open an issue</a>.', f'Hibát találtál, vagy van egy ötleted? <a href="{ISSUES}">Nyiss egy issue-t</a>.')}</p>
      </div>
      <div class="hero-actions">
        <a class="btn btn-primary" href="{L("getting-started")}">{T("Get started", "Első lépések")}</a>
        <a class="btn btn-secondary" href="{L("examples")}">{T("See examples", "Példák")}</a>
        <a class="btn btn-secondary" href="{L("docs")}">{T("Browse the docs", "Dokumentáció")}</a>
      </div>
    </div>
  </div>
</section>
</main>"""
    return path, layout(lang, "home", path,
                        T("MacEngine · 2D game framework for macOS", "MacEngine · 2D játékkeretrendszer macOS-re"),
                        T("A small 2D game framework for macOS, written in C++ and rendered with Metal.",
                          "Egy kis 2D játékkeretrendszer macOS-re, C++-ban írva, Metal rendereléssel."), body, "home")


EXAMPLES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "examples")

EXAMPLES = [
    {
        "id": "pong", "file": "pong.cpp",
        "title": ("Pong", "Pong"),
        "desc": ("The classic two-player game. Shapes, keyboard input, <code>Rect</code> collisions and a score drawn as text.",
                 "A klasszikus kétszemélyes játék. Alakzatok, billentyűzet, <code>Rect</code> ütközés és szövegként kiírt pontszám."),
        "controls": [("<kbd>W</kbd> <kbd>S</kbd>", ("left paddle", "bal ütő")), ("<kbd>↑</kbd> <kbd>↓</kbd>", ("right paddle", "jobb ütő"))],
        "needs": None,
        "docs": ["drawing", "input", "math"],
        "media": ("video:pong", 960, 666),
    },
    {
        "id": "bouncing-balls", "file": "bouncing-balls.cpp",
        "title": ("Bouncing balls", "Pattogó labdák"),
        "desc": ("Click to drop balls that fall, bounce and make a sound. Mouse input, a <code>std::vector</code> of objects, simple gravity and sound effects.",
                 "Kattintásra labdák esnek le, pattognak és hangot adnak. Egér, objektumok egy <code>std::vector</code>-ban, egyszerű gravitáció és hangeffekt."),
        "controls": [(("left click", "bal klikk"), ("new ball", "új labda")), (("right click", "jobb klikk"), ("clear", "törlés"))],
        "needs": ("Nothing. The sound is a built-in macOS sound (<code>Pop.aiff</code>).",
                  "Semmi. A hang a macOS beépített hangja (<code>Pop.aiff</code>)."),
        "docs": ["input", "sound"],
        "media": None,
    },
    {
        "id": "character", "file": "character.cpp",
        "title": ("Animated character", "Animált karakter"),
        "desc": ("A character that stands, walks, runs and attacks. Sprite sheet, named clips, <code>flipX</code>, <code>speed</code> and a one-shot clip with <code>isFinished()</code>.",
                 "Egy karakter, ami áll, sétál, fut és támad. Sprite sheet, elnevezett klipek, <code>flipX</code>, <code>speed</code> és egy egyszer lejátszott klip az <code>isFinished()</code>-del."),
        "controls": [("<kbd>A</kbd> <kbd>D</kbd>", ("walk", "séta")), ("<kbd>Shift</kbd>", ("run", "futás")), ("<kbd>Space</kbd>", ("attack", "támadás"))],
        "needs": ("<code>player.png</code> (download it below). Put it in the folder you start the program from.",
                  "<code>player.png</code> (lent letölthető). Abba a mappába tedd, ahonnan a programot indítod."),
        "docs": ["sprites"],
        "media": ("example-character.gif", 640, 260),
        "assets": [("player.png", "example-character-sheet.png",
                    ("The sprite sheet: 3 rows and 6 columns of 32 × 32 pixel frames. Row 0 is idle, row 1 is running, row 2 is attacking. Free to use in your own games.",
                     "A sprite sheet: 3 sor és 6 oszlop, 32 × 32 pixeles képkockák. A 0. sor az állás, az 1. a futás, a 2. a támadás. Szabadon használhatod a saját játékaidban."))],
    },
    {
        "id": "camera", "file": "camera.cpp",
        "title": ("Camera world", "Bejárható világ kamerával"),
        "desc": ("A big checkered world that is larger than the window. The camera smoothly follows the player, zooms with the scroll wheel and rotates. Clicking places a marker in the world using <code>ScreenToWorld</code>.",
                 "Egy nagy, kockás világ, ami nagyobb az ablaknál. A kamera simán követi a játékost, görgővel nagyít és forog. Kattintásra jelölő kerül a világba a <code>ScreenToWorld</code> segítségével."),
        "controls": [("<kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd>", ("move", "mozgás")), (("scroll", "görgetés"), ("zoom", "nagyítás")),
                     ("<kbd>Q</kbd> <kbd>E</kbd>", ("rotate", "forgatás")), ("<kbd>R</kbd>", ("reset", "visszaállítás")), (("click", "kattintás"), ("place marker", "jelölő lerakása"))],
        "needs": None,
        "docs": ["camera", "math"],
        "media": None,
    },
    {
        "id": "name-input", "file": "name-input.cpp",
        "title": ("Name input", "Névbeírás"),
        "desc": ("A text box for the player’s name with a blinking cursor and a letter limit. Hungarian accented letters work too (the built-in font has no other accented letters). Text input, UTF-8 helpers and centered text with <code>MeasureText</code>.",
                 "Szövegmező a játékos nevéhez, villogó kurzorral és betűlimittel. A magyar ékezetes betűk is működnek (más ékezetes betű nincs a beépített betűtípusban). Szövegbevitel, UTF-8 segédfüggvények és középre igazított szöveg a <code>MeasureText</code>-tel."),
        "controls": [(("type", "gépelés"), ("name", "név")), ("<kbd>Backspace</kbd>", ("delete", "törlés")), ("<kbd>Enter</kbd>", ("done", "kész")), ("<kbd>Esc</kbd>", ("back", "vissza"))],
        "needs": None,
        "docs": ["input", "drawing"],
        "media": None,
    },
]

EXAMPLE_CMAKE = """cmake_minimum_required(VERSION 3.20)
project(Example)

set(CMAKE_CXX_STANDARD 20)

find_package(MacEngine REQUIRED)

add_executable(Example main.cpp)
target_link_libraries(Example PRIVATE MacEngine::MacEngine)"""


def example_source(ex):
    with open(os.path.join(EXAMPLES_DIR, ex["file"]), encoding="utf-8") as f:
        return f.read().rstrip("\n")


def build_examples(lang):
    T = make_T(lang)
    path = page_path(lang, "examples")
    d = Doc(lang)
    L = (lambda s: href(path, page_path(lang, s)))
    titles = {slug: (en, hu) for slug, en, hu in DOC_PAGES}

    d.p(f'Each example is one <code>main.cpp</code>. Put it in a folder with this <code>CMakeLists.txt</code>, then build it like in <a href="{L("getting-started")}#first-program">Getting started</a>. Every example builds with MacEngine {VERSION}. The ZIP button gives you a ready folder with the code, the <code>CMakeLists.txt</code> and any images it needs.',
        f'Minden példa egyetlen <code>main.cpp</code>. Tedd egy mappába ezzel a <code>CMakeLists.txt</code>-vel, és fordítsd le úgy, mint az <a href="{L("getting-started")}#first-program">Első lépések</a> oldalon. Minden példa lefordul a MacEngine {VERSION} verzióval. A ZIP gombbal egy kész mappát kapsz a kóddal, a <code>CMakeLists.txt</code>-vel és a szükséges képekkel.')
    d.code(EXAMPLE_CMAKE, "cmake", "CMakeLists.txt")
    d.parts.append(f'<p><a class="btn btn-secondary btn-small" href="{{ROOT}}downloads/CMakeLists.txt" download>{icon("download")}CMakeLists.txt</a></p>')

    for ex in EXAMPLES:
        d.h2(ex["id"], *ex["title"])
        d.p(*ex["desc"])
        if ex["media"]:
            img, w, h = ex["media"]
            if img.startswith("video:"):
                d.raw(f'<figure class="media example-media is-video">{video(img[6:], w, h, T(*ex["title"]), lang)}</figure>')
            else:
                d.raw(f'<figure class="media example-media"><img src="{{ASSETS}}img/{img}" width="{w}" height="{h}" alt="{T(*ex["title"])}" loading="lazy" decoding="async"></figure>')
        controls = "".join(
            f'<li>{c[0] if isinstance(c[0], str) else T(*c[0])} <span>{T(*c[1])}</span></li>' for c in ex["controls"])
        d.raw(f'<div class="example-meta"><div><p class="meta-label">{T("Controls", "Irányítás")}</p><ul class="controls">{controls}</ul></div>'
              f'<div><p class="meta-label">{T("Needs", "Kell hozzá")}</p><p>{T(*ex["needs"]) if ex["needs"] else T("Nothing, just MacEngine.", "Semmi, csak a MacEngine.")}</p></div>'
              f'<div><p class="meta-label">{T("Read more", "Bővebben")}</p><p>' + ", ".join(f'<a href="{L(s)}">{T(*titles[s])}</a>' for s in ex["docs"]) + '</p></div></div>')
        for asset, preview, caption in ex.get("assets", []):
            d.raw(f'<figure class="asset-preview"><img src="{{ASSETS}}img/{preview}" alt="{asset}" loading="lazy">'
                  f'<figcaption><code>{asset}</code> · {T(*caption)}</figcaption></figure>')
        d.code(example_source(ex), "cpp", "main.cpp")
        buttons = [f'<a class="btn btn-primary btn-small" href="{{ROOT}}downloads/{ex["id"]}.zip" download>{icon("download")}{T("Download everything (ZIP)", "Minden letöltése (ZIP)")}</a>',
                   f'<a class="btn btn-secondary btn-small" href="{{ROOT}}downloads/{ex["id"]}/main.cpp" download="main.cpp">{icon("download")}main.cpp</a>']
        for asset, _, _ in ex.get("assets", []):
            buttons.append(f'<a class="btn btn-secondary btn-small" href="{{ROOT}}downloads/{ex["id"]}/{asset}" download="{asset}">{icon("download")}{asset}</a>')
        d.parts.append('<p class="download-row">' + "".join(buttons) + '</p>')

    title = T("Examples", "Példák")
    intro = T("Small, complete programs you can build and run right away.",
              "Kis, teljes programok, amiket azonnal lefordíthatsz és futtathatsz.")
    return path, simple_page(lang, "examples", path, title, intro, d, "examples")


CHANGELOG = [
    {
        "version": "0.3.0", "date": "2026-12-12",
        "summary": ("This version adds sprites, sprite sheets and animated sprites.",
                    "Ez a verzió sprite-okat, sprite sheeteket és animált sprite-okat hoz."),
        "items": [
            ("<b>Sprite:</b> an image with size, rotation, origin, tint and flipping. A sprite does not store its position, so one sprite can be drawn in many places. <code>draw()</code> is <code>virtual</code>, so you can make your own sprite type.",
             "<b>Sprite:</b> kép mérettel, forgatással, középponttal, színezéssel és tükrözéssel. A sprite nem tárol pozíciót, így egy sprite sok helyre kirajzolható. A <code>draw()</code> <code>virtual</code>, így saját sprite típust is készíthetsz."),
            ("<b>SpriteSheet:</b> splits an image into a grid of cells: <code>SpriteSheet(texture, rows, columns)</code>.",
             "<b>SpriteSheet:</b> egy képet cellákból álló rácsra oszt: <code>SpriteSheet(texture, rows, columns)</code>."),
            ("<b>AnimatedSprite:</b> plays named clips from a sprite sheet: <code>addClip</code>, <code>play</code>, <code>update</code>, <code>stop</code>, <code>pause</code>, <code>resume</code>, <code>setFrame</code>, <code>isPlaying</code>, <code>isFinished</code>, <code>speed</code>, <code>loopCount</code>. <code>play()</code> can be called every frame, it does not restart a clip that is already playing.",
             "<b>AnimatedSprite:</b> elnevezett klipeket játszik le egy sprite sheetből: <code>addClip</code>, <code>play</code>, <code>update</code>, <code>stop</code>, <code>pause</code>, <code>resume</code>, <code>setFrame</code>, <code>isPlaying</code>, <code>isFinished</code>, <code>speed</code>, <code>loopCount</code>. A <code>play()</code> minden képkockánál hívható, a már futó klipet nem indítja újra."),
        ],
        "docs": "sprites",
    },
    {
        "version": "0.2.0", "date": "2026-12-03",
        "summary": ("This version adds sound effects and text input.", "Ez a verzió hangeffekteket és szövegbevitelt hoz."),
        "items": [
            ("<b>Sound effects:</b> <code>LoadSound</code>, <code>PlaySound</code>, <code>PauseSound</code>, <code>ResumeSound</code>, <code>StopSound</code>, <code>StopAllSounds</code>, <code>SetSoundVolume</code>, <code>IsSoundPlaying</code>, <code>UnloadSound</code>. Supports WAV, MP3, AIFF and M4A. The same sound can play several times at once.",
             "<b>Hangeffektek:</b> <code>LoadSound</code>, <code>PlaySound</code>, <code>PauseSound</code>, <code>ResumeSound</code>, <code>StopSound</code>, <code>StopAllSounds</code>, <code>SetSoundVolume</code>, <code>IsSoundPlaying</code>, <code>UnloadSound</code>. WAV, MP3, AIFF és M4A fájlokkal működik. Ugyanaz a hang egyszerre többször is szólhat."),
            ("<b>Text input:</b> <code>GetCharPressed</code>, <code>GetTextPressed</code>.",
             "<b>Szövegbevitel:</b> <code>GetCharPressed</code>, <code>GetTextPressed</code>."),
            ("<b>UTF-8 helpers:</b> <code>AppendUtf8</code>, <code>PopUtf8</code>, <code>Utf8Length</code> (for accented letters like á, ő, ű).",
             "<b>UTF-8 segédfüggvények:</b> <code>AppendUtf8</code>, <code>PopUtf8</code>, <code>Utf8Length</code> (ékezetes betűkhöz, mint az á, ő, ű)."),
        ],
        "docs": "sound",
    },
    {
        "version": "0.1.0", "date": "2026-11-27",
        "summary": ("The first release of MacEngine.", "A MacEngine első kiadása."),
        "items": [
            ("Window, shapes, textures, text and a 2D camera", "Ablak, alakzatok, textúrák, szöveg és 2D kamera"),
            ("Keyboard input by label or physical position, and mouse input", "Billentyűzet felirat vagy fizikai hely szerint, és egér"),
            ("Native macOS menu bar", "macOS menüsor"),
            ("Universal binary (Apple Silicon and Intel), macOS 13 or newer", "Univerzális bináris (Apple Silicon és Intel), macOS 13 vagy újabb"),
        ],
        "docs": "getting-started",
    },
]

HU_MONTHS = ["január", "február", "március", "április", "május", "június", "július", "augusztus",
             "szeptember", "október", "november", "december"]
EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
             "October", "November", "December"]


MONTHS = {
    "en": EN_MONTHS,
    "hu": HU_MONTHS,
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
    "it": ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"],
    "pl": ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września", "października", "listopada", "grudnia"],
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
}


def nice_date(lang, iso):
    y, m, dd = (int(x) for x in iso.split("-"))
    month = MONTHS[lang][m - 1]
    if lang == "en":
        return f"{month} {dd}, {y}"
    if lang == "hu":
        return f"{y}. {month} {dd}."
    if lang == "de":
        return f"{dd}. {month} {y}"
    if lang == "es":
        return f"{dd} de {month} de {y}"
    return f"{dd} {month} {y}"


def build_changelog(lang):
    T = make_T(lang)
    path = page_path(lang, "changelog")
    d = Doc(lang)
    L = (lambda s: href(path, page_path(lang, s)))
    for i, rel in enumerate(CHANGELOG):
        vid = "v" + rel["version"].replace(".", "-")
        latest = f'<span class="badge-new">{T("Latest", "Legújabb")}</span>' if i == 0 else ""
        d.toc.append(("h2", vid, rel["version"]))
        d.parts.append(f'<h2 id="{vid}">MacEngine {rel["version"]}{latest}<a class="heading-anchor" href="#{vid}" aria-hidden="true">#</a></h2>')
        d.parts.append(f'<p class="release-date"><time datetime="{rel["date"]}">{nice_date(lang, rel["date"])}</time></p>')
        d.p(*rel["summary"])
        d.ul(rel["items"])
        d.parts.append(f'<p class="release-links"><a href="{REPO}/releases/tag/v{rel["version"]}">{T("Release on GitHub", "Kiadás a GitHubon")} →</a>'
                       f'<a href="{L(rel["docs"])}">{T("Docs", "Dokumentáció")} →</a></p>')
    d.note("<strong>Coming next</strong><p>Work on 0.4 has started. It adds Windows support with an OpenGL renderer. The name stays MacEngine.</p>",
           "<strong>Ezután jön</strong><p>A 0.4 fejlesztése már elkezdődött. Windows támogatást hoz OpenGL rendererrel. A név marad MacEngine.</p>", "tip")
    title = T("What’s new", "Újdonságok")
    intro = T("Every MacEngine release, newest first.", "Az összes MacEngine kiadás, a legújabb van felül.")
    return path, simple_page(lang, "changelog", path, title, intro, d, "changelog")


def simple_page(lang, slug, path, title, intro, d, active):
    T = make_T(lang)
    toc_items = "".join(
        f'<li class="{"sub" if lvl == "h3" else ""}"><a href="#{i}">{t}</a></li>' for lvl, i, t in d.toc)
    toc = f'<aside class="docs-toc"><nav aria-label="{T("On this page", "Ezen az oldalon")}"><p class="nav-title">{T("On this page", "Ezen az oldalon")}</p><ul>{toc_items}</ul></nav></aside>'
    body = f"""<div class="page-layout">
<main class="docs-content" id="main">
<h1>{title}</h1>
<p class="intro">{intro}</p>
{"".join(d.parts)}
</main>
{toc}
</div>"""
    return layout(lang, slug, path, f"{title} · MacEngine", intro, body, active)


# ---------------------------------------------------------------- search index

TAG_RE = re.compile(r"<[^>]+>")
HEADING_RE = re.compile(r'<(h1|h2|h3)( id="([^"]+)")?[^>]*>(.*?)</\1>', re.S)


def strip_tags(s):
    s = re.sub(r'<a class="heading-anchor".*?</a>', "", s)
    s = re.sub(r'<span class="(badge-new|badge-platform)".*?</span>', "", s)
    s = re.sub(r'<button.*?</button>', "", s)
    return html.unescape(re.sub(r"\s+", " ", TAG_RE.sub(" ", s))).strip()


from search_keywords import SECTION_KEYWORDS, API_KEYWORDS, PAGE_KEYWORDS

ROW_RE = re.compile(r"<tr>(.*?)</tr>", re.S)
CELL_RE = re.compile(r"<td>(.*?)</td>", re.S)
IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def page_slug(rel):
    name = rel.rsplit("/", 1)[-1].replace(".html", "")
    if rel.startswith("docs/") and name == "index":
        return "docs"
    return "home" if name == "index" else name


def index_page(path, content):
    m = re.search(r'<main[^>]*>(.*)</main>', content, re.S)
    if not m:
        return []
    main_html = m.group(1)
    main_html = re.sub(r'<div class="breadcrumb">.*?</div>', "", main_html, flags=re.S)
    main_html = re.sub(r'<nav class="pager".*?</nav>', "", main_html, flags=re.S)
    page_title = strip_tags(re.search(r"<h1[^>]*>(.*?)</h1>", main_html, re.S).group(1))
    rel = path.split("/", 1)[1] if path.split("/", 1)[0] in LANGS else path
    slug = page_slug(rel)
    kind = {"examples": "example", "faq": "faq", "changelog": "release"}.get(slug, "section")

    entries = []
    heads = list(HEADING_RE.finditer(main_html))
    for i, h in enumerate(heads):
        start = h.end()
        end = heads[i + 1].start() if i + 1 < len(heads) else len(main_html)
        chunk = main_html[start:end]
        level, anchor = h.group(1), h.group(3)
        if level != "h1" and not anchor:
            continue
        heading = strip_tags(h.group(4))
        text = strip_tags(chunk)
        if level == "h1":
            entries.append({"t": "page", "p": page_title, "h": page_title, "u": clean_path(rel) or "./", "x": text[:400], "k": ""})
            continue
        keywords = SECTION_KEYWORDS.get(f"{slug}#{anchor}", "")
        url = f"{clean_path(rel)}#{anchor}"
        if slug != "api":
            entries.append({"t": kind, "p": page_title, "h": heading, "u": url, "x": text[:1500], "k": keywords})

        # Every row of a function/type table becomes its own result.
        for row in ROW_RE.findall(chunk):
            cells = CELL_RE.findall(row)
            if len(cells) < 2 or "<code>" not in cells[0]:
                continue
            name = strip_tags(cells[0])
            if slug == "api":
                continue
            names = [n for n in IDENT_RE.findall(re.sub(r"\(.*?\)", "", name))]
            extra = " ".join(API_KEYWORDS.get(n, "") for n in names)
            entries.append({
                "t": "api",
                "p": f"{page_title} › {heading}",
                "h": name,
                "u": url,
                "x": strip_tags(cells[1]),
                "a": extra.strip(),
                "k": keywords,
            })

    if entries and entries[0]["t"] == "page":
        entries[0]["k"] = PAGE_KEYWORDS.get(slug, "")
    return entries


def write_search_index(lang, entries):
    import json
    data = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
    return f"assets/js/search-{lang}.js", f"window.MACENGINE_SEARCH={data};\n"


# ---------------------------------------------------------------- 404

def build_404():
    # The script fixes two kinds of address before showing the error: /docs/window/ -> /docs/window,
    # and the example files, which used to be under /examples/ and are now under /downloads/.
    base = SITE_URL
    return "404.html", f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found · MacEngine</title>
<meta name="robots" content="noindex">
<script>(function(){{var p=location.pathname,m=p.match(/^\\/examples(\\/.+\\.(?:zip|cpp|png|txt))$/),q=m?"/downloads"+m[1]:/^\\/([a-z]{{2}}\\/)?(docs\\/[a-z-]+|examples|changelog)\\/$/.test(p)?p.slice(0,-1):p;if(q!==p)location.replace(location.origin+q+location.search+location.hash)}})()</script>
<base href="{base}">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" href="assets/img/favicon-96.png" sizes="96x96">
<link rel="icon" type="image/png" href="assets/img/icon-192.png" sizes="192x192">
<link rel="stylesheet" href="assets/css/style.css">
</head>
<body class="not-found">
<main id="main" class="not-found-main">
  <img src="assets/img/icon-256.webp" width="120" height="120" alt="">
  <p class="not-found-code">404</p>
  <h1>Page not found</h1>
  <p>This page does not exist, or it has moved.</p>
  <div class="hero-actions">
    <a class="btn btn-primary" href="./">Home</a>
    <a class="btn btn-secondary" href="docs/">Docs</a>
  </div>
  <p class="not-found-langs">{" · ".join(f'<a href="{l}/" lang="{l}" hreflang="{l}">{LANG_NAMES[l]}</a>' for l in LANGS if l != "en")}</p>
</main>
</body>
</html>
"""


def main():
    pages = []
    for lang in LANGS:
        lang_pages = [build_home(lang), build_docs_index(lang), build_examples(lang), build_changelog(lang)]
        for i, (slug, en, hu) in enumerate(DOC_PAGES):
            lang_pages.append(build_doc(lang, slug, en, hu, i))
        entries = []
        for path, content in lang_pages[1:]:
            entries.extend(index_page(path, content))
        for e in entries:
            for key in ("k", "x", "a"):
                if key in e and not e[key]:
                    del e[key]
        pages.extend(lang_pages)
        pages.append(write_search_index(lang, entries))
    pages.append(build_404())
    pages += [build_sitemap(), build_robots(), build_manifest(), build_llms(), ("CNAME", DOMAIN + "\n")]
    pages += build_video_captions()
    # Google Search Console ownership check. Keep this file, or the site loses its verified status.
    pages.append((GOOGLE_VERIFICATION, f"google-site-verification: {GOOGLE_VERIFICATION}"))
    pages.append(("downloads/CMakeLists.txt", EXAMPLE_CMAKE + "\n"))
    import runpy
    runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_assets.py"))
    for ex in EXAMPLES:
        pages.append((f"downloads/{ex['id']}/main.cpp", example_source(ex) + "\n"))
    for path, content in pages:
        full = os.path.join(OUT, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)
        print("wrote", path)

    import zipfile
    for ex in EXAMPLES:
        folder = os.path.join(OUT, "downloads", ex["id"])
        # Fixed timestamps, so the ZIP only changes (in git too) when its content changes.
        def add(z, name, data):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
        with zipfile.ZipFile(os.path.join(OUT, "downloads", ex["id"] + ".zip"), "w", zipfile.ZIP_DEFLATED) as z:
            add(z, f"{ex['id']}/CMakeLists.txt", EXAMPLE_CMAKE + "\n")
            with open(os.path.join(folder, "main.cpp"), "rb") as f:
                add(z, f"{ex['id']}/main.cpp", f.read())
            for asset, _, _ in ex.get("assets", []):
                with open(os.path.join(folder, asset), "rb") as f:
                    add(z, f"{ex['id']}/{asset}", f.read())
        print("wrote", f"downloads/{ex['id']}.zip")

    runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_og.py"))
    runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_media.py"))
    from PIL import Image
    icon_src = os.path.join(os.path.dirname(OUT), "MacEngineIcon", "MacEngineIcon.png")
    # Hero icon as WebP in three sizes (the page picks one with srcset)
    with Image.open(os.path.join(OUT, "assets", "img", "icon-512.png")) as big:
        for size in (128, 256, 512):
            big.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, "assets", "img", f"icon-{size}.webp"), quality=86, method=6)
        big.resize((56, 56), Image.LANCZOS).save(os.path.join(OUT, "assets", "img", "logo-56.webp"), quality=90, method=6)
        big.resize((96, 96), Image.LANCZOS).save(os.path.join(OUT, "assets", "img", "favicon-96.png"), optimize=True)
    with Image.open(os.path.join(OUT, "assets", "img", "icon-256.png")) as small:
        small.save(os.path.join(OUT, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    if os.path.exists(icon_src):
        with Image.open(icon_src) as big:
            for size in (192, 512):
                big.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, "assets", "img", f"icon-{size}.png"), optimize=True)
    add_link_titles()
    add_cache_busting()
    i18n.write_report()


LINK_RE = re.compile(r"<a\b([^>]*)>(.*?)</a>", re.S)
HEADING_ID_RE = re.compile(r'<h([1-3])(?: id="([^"]+)")?[^>]*>(.*?)</h\1>', re.S)


def clean_heading(inner):
    inner = re.sub(r'<a class="heading-anchor".*?</a>', "", inner, flags=re.S)
    inner = re.sub(r'<span class="badge[^"]*".*?</span>', "", inner, flags=re.S)
    return " ".join(strip_tags(inner).split())


def add_link_titles():
    """Give every link a descriptive title, and every image an alt text.
    The title comes from where the link points: the page title, the section
    heading, the downloaded file or the external site."""
    pages = {}
    for folder, _, files in os.walk(OUT):
        if "/_build" in folder:
            continue
        for name in files:
            if name.endswith(".html"):
                path = os.path.join(folder, name)
                with open(path, encoding="utf-8") as f:
                    text = f.read()
                if '<html lang="' not in text:
                    continue
                rel = os.path.relpath(path, OUT)
                title = re.search(r"<title>(.*?)</title>", text, re.S)
                h1 = re.search(r"<h1[^>]*>(.*?)</h1>", text, re.S)
                pages[rel] = {
                    "text": text,
                    "lang": re.search(r'<html lang="(\w+)"', text).group(1),
                    "title": html.unescape(title.group(1)) if title else "MacEngine",
                    "h1": clean_heading(h1.group(1)) if h1 else "",
                    "ids": {m.group(2): clean_heading(m.group(3)) for m in HEADING_ID_RE.finditer(text) if m.group(2)},
                }

    def external_title(url, T):
        if url.startswith(RELEASE) or "/releases/latest" in url:
            return T(f"Download MacEngine {VERSION} from GitHub", f"MacEngine {VERSION} letöltése a GitHubról")
        m = re.search(r"/releases/tag/v([0-9.]+)", url)
        if m:
            return T("MacEngine {} release on GitHub", "A MacEngine {} kiadás a GitHubon").format(m.group(1))
        if url.startswith(ISSUES):
            return T("Report a bug or suggest a feature on GitHub", "Hibajelentés vagy ötlet beküldése a GitHubon")
        if url.endswith("/LICENSE"):
            return T("MacEngine license (zlib) on GitHub", "A MacEngine licence (zlib) a GitHubon")
        if url.rstrip("/") == REPO:
            return T("MacEngine source code on GitHub", "A MacEngine forráskódja a GitHubon")
        if "font8x8" in url:
            return T("font8x8, the public domain font MacEngine's text is based on", "font8x8, a közkincs betűtípus, amin a MacEngine szövege alapul")
        host = re.sub(r"^https?://", "", url).split("/")[0]
        return T("Opens {}", "Megnyitja: {}").format(host)

    def link_title(src_rel, href, inner, attrs, info):
        T = make_T(info["lang"])
        text = " ".join(strip_tags(inner).split())
        cls = re.search(r'class="([^"]*)"', attrs)
        cls = cls.group(1) if cls else ""
        if "skip-link" in cls:
            return T("Skip to the main content", "Ugrás a fő tartalomhoz")
        if "heading-anchor" in cls:
            heading = info["ids"].get(href.lstrip("#"), "")
            return T("Link to this section: {}", "Hivatkozás erre a szakaszra: {}").format(heading)
        if href.startswith(SITE_URL):
            href = href[len(SITE_URL):] or "index.html"
            if href.endswith("/"):
                href += "index.html"
            src_dir = ""
        elif href.startswith(("http://", "https://")):
            return external_title(href, T)
        else:
            src_dir = os.path.dirname(src_rel)
        if href.startswith("mailto:"):
            return T("Send an email", "E-mail küldése")
        target, _, anchor = href.partition("#")
        if not target:
            heading = info["ids"].get(anchor, text)
            return T("Jump to: {}", "Ugrás ide: {}").format(heading)
        target_rel = os.path.normpath(os.path.join(src_dir, target))
        if target.endswith("/") or target in (".", "./"):
            target_rel = os.path.normpath(os.path.join(target_rel, "index.html"))
        elif "." not in os.path.basename(target_rel):
            target_rel += ".html"
        if "download" in attrs or not target_rel.endswith(".html"):
            name = os.path.basename(target_rel)
            m = re.search(r'download="([^"]+)"', attrs)
            if m:
                name = m.group(1)
            if name.endswith(".zip"):
                return T("Download {}: the complete example in one folder", "{} letöltése: a teljes példa egy mappában").format(name)
            return T("Download {}", "{} letöltése").format(name)
        page = pages.get(target_rel)
        if not page:
            return text
        if "brand" in cls:
            return T("MacEngine home page", "MacEngine főoldal")
        if anchor and anchor in page["ids"]:
            return f"{page['ids'][anchor]} · {page['h1'] or page['title']}"
        return page["title"]

    for rel, info in pages.items():
        T = make_T(info["lang"])

        def fix_link(m, rel=rel, info=info):
            attrs, inner = m.group(1), m.group(2)
            href = re.search(r'href="([^"]*)"', attrs)
            if not href:
                return m.group(0)
            url = html.unescape(href.group(1))
            # Links to other sites (GitHub, ...) open in a new tab. noopener keeps
            # the other site from controlling this tab.
            external = url.startswith(("http://", "https://")) and not url.startswith(SITE_URL)
            if external and "target=" not in attrs:
                attrs += ' target="_blank" rel="noopener"'
            if "title=" in attrs:
                return f"<a{attrs}>{inner}</a>"
            title = link_title(rel, url, inner, attrs, info)
            if title and external:
                title += T(" (opens in a new tab)", " (új lapon nyílik meg)")
            if not title:
                return f"<a{attrs}>{inner}</a>"
            return f'<a{attrs} title="{html.escape(title, quote=True)}">{inner}</a>'

        text = LINK_RE.sub(fix_link, info["text"])
        text = text.replace('alt="">MacEngine <span class="version">', f'alt="{T("MacEngine logo", "MacEngine logó")}">MacEngine <span class="version">')
        text = re.sub(r'(<img [^>]*icon-256\.(?:png|webp)"[^>]*) alt=""', lambda m: m.group(1) + f' alt="{T("MacEngine logo", "MacEngine logó")}"', text)
        if text != info["text"]:
            with open(os.path.join(OUT, rel), "w", encoding="utf-8") as f:
                f.write(text)


def add_cache_busting():
    """Add ?v=<content hash> to CSS/JS links, so browsers load a changed file
    right away instead of an old cached copy."""
    import hashlib
    versions = {}
    for rel in ["css/style.css", "css/mobile.css", "js/main.js"] + [f"js/search-{l}.js" for l in LANGS]:
        with open(os.path.join(OUT, "assets", rel), "rb") as f:
            versions[rel] = hashlib.sha1(f.read()).hexdigest()[:10]
    pattern = re.compile(r'assets/(css/style\.css|css/mobile\.css|js/main\.js|js/search-[a-z]{2}\.js)(\?v=[0-9a-f]+)?"')
    for folder, _, files in os.walk(OUT):
        if "/_build" in folder or "/downloads" in folder:
            continue
        for name in files:
            if not name.endswith(".html"):
                continue
            path = os.path.join(folder, name)
            with open(path, encoding="utf-8") as f:
                text = f.read()
            new = pattern.sub(lambda m: f'assets/{m.group(1)}?v={versions[m.group(1)]}"', text)
            if new != text:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new)


main()
