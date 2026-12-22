//
//  Window.cpp
//  MyTool
//
//  Created by Gulyás Péter István on 2026. 12. 16..
//

#include "../../../../Core/Window/Window.h"
#include "../../../../Core/Time/Time.h"
#include "../../../../Core/Input/Input.h"
#include "../../../../Core/Display/DisplayMetrics.h"
#include "../../../../Renderer/Renderer.h"
#include "../../../../Core/Window/DefaultIconData.h"
#include "../../../../Core/Image/Image.h"
#include "../../Input/WinKeyMap.h"
#include <windows.h>
#include <algorithm>
#include <iostream>
#include <string>

static const wchar_t* kClassName = L"MacEngineWindow";

static std::wstring ToWide(const std::string& text) {
	int length = MultiByteToWideChar(CP_UTF8, 0, text.c_str(), -1, nullptr, 0);
	std::wstring result(length, L'\0');
	MultiByteToWideChar(CP_UTF8, 0, text.c_str(), -1, result.data(), length);
	result.pop_back();
	return result;
}

static LRESULT CALLBACK WndProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam) {
	if (msg == WM_NCCREATE) {
		auto* create = reinterpret_cast<CREATESTRUCTW*>(lParam);
		SetWindowLongPtrW(hwnd, GWLP_USERDATA, reinterpret_cast<LONG_PTR>(create->lpCreateParams));
	}
	if (msg == WM_CLOSE) {
		auto* shouldClose = reinterpret_cast<bool*>(GetWindowLongPtrW(hwnd, GWLP_USERDATA));
		if (shouldClose) *shouldClose = true;
		return 0;
	}
	if (msg == WM_KEYDOWN || msg == WM_KEYUP || msg == WM_SYSKEYDOWN || msg == WM_SYSKEYUP) {
		bool down = (msg == WM_KEYDOWN || msg == WM_SYSKEYDOWN);
		unsigned int virtualKey = static_cast<unsigned int>(wParam);
		unsigned int code = (lParam >> 16) & 0xFF;
		if (lParam & (1 << 24)) code |= 0x100;

		Engine::Key key = down ? Engine::LogicalKeyDown(virtualKey, code) : Engine::LogicalKeyUp(virtualKey, code);
		Engine::Internal::Input_SetKey(key, down);
		Engine::Internal::Input_SetPhysicalKey(Engine::TranslateKey(code), down);
		if (down) Engine::Internal::Input_SetKeyRepeated(key);

		if (key == Engine::Key::LeftControl) {
			Engine::Internal::Input_SetKey(Engine::Key::LeftCommand, down);
			Engine::Internal::Input_SetPhysicalKey(Engine::Key::LeftCommand, down);
		}
		if (key == Engine::Key::RightControl) {
			Engine::Internal::Input_SetKey(Engine::Key::RightCommand, down);
			Engine::Internal::Input_SetPhysicalKey(Engine::Key::RightCommand, down);
		}
	}
	return DefWindowProcW(hwnd, msg, wParam, lParam);
}

static void RegisterWindowClass() {
	static bool registered = false;
	if (registered) return;

	WNDCLASSEXW wc = {};
	wc.cbSize = sizeof(wc);
	wc.style = CS_HREDRAW | CS_VREDRAW | CS_OWNDC;
	wc.lpfnWndProc = WndProc;
	wc.hInstance = GetModuleHandleW(nullptr);
	wc.hCursor = LoadCursorW(nullptr, IDC_ARROW);
	wc.hbrBackground = static_cast<HBRUSH>(GetStockObject(BLACK_BRUSH));
	wc.lpszClassName = kClassName;
	RegisterClassExW(&wc);

	registered = true;
}

static bool HasStyle(HWND hwnd, LONG_PTR bits) {
	return (GetWindowLongPtrW(hwnd, GWL_STYLE) & bits) != 0;
}

static void SetStyle(HWND hwnd, LONG_PTR bits, bool enable) {
	LONG_PTR style = GetWindowLongPtrW(hwnd, GWL_STYLE);
	style = enable ? (style | bits) : (style & ~bits);
	SetWindowLongPtrW(hwnd, GWL_STYLE, style);
	SetWindowPos(hwnd, nullptr, 0, 0, 0, 0, SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE);
}

static HICON CreateIconFromImage(const Engine::Internal::Image& image) {
	BITMAPV5HEADER header = {};
	header.bV5Size = sizeof(header);
	header.bV5Width = image.width;
	header.bV5Height = -image.height;
	header.bV5Planes = 1;
	header.bV5BitCount = 32;
	header.bV5Compression = BI_BITFIELDS;
	header.bV5RedMask = 0x00FF0000;
	header.bV5GreenMask = 0x0000FF00;
	header.bV5BlueMask = 0x000000FF;
	header.bV5AlphaMask = 0xFF000000;

	void* bits = nullptr;
	HDC screen = GetDC(nullptr);
	HBITMAP color = CreateDIBSection(screen, reinterpret_cast<BITMAPINFO*>(&header), DIB_RGB_COLORS, &bits, nullptr, 0);
	ReleaseDC(nullptr, screen);
	if (!color) return nullptr;

	auto* destination = static_cast<uint8_t*>(bits);
	for (size_t i = 0; i < image.rgba.size(); i += 4) {
		destination[i + 0] = image.rgba[i + 2];
		destination[i + 1] = image.rgba[i + 1];
		destination[i + 2] = image.rgba[i + 0];
		destination[i + 3] = image.rgba[i + 3];
	}

	HBITMAP mask = CreateBitmap(image.width, image.height, 1, 1, nullptr);
	if (!mask) {
		DeleteObject(color);
		return nullptr;
	}

	ICONINFO info = {};
	info.fIcon = TRUE;
	info.hbmMask = mask;
	info.hbmColor = color;
	HICON icon = CreateIconIndirect(&info);

	DeleteObject(color);
	DeleteObject(mask);
	return icon;
}

static HICON CreateSizedIcon(const Engine::Internal::Image& image, int width, int height) {
	Engine::Internal::Image sized;
	if (!Engine::Internal::Image_Resize(image, width, height, sized)) return nullptr;
	return CreateIconFromImage(sized);
}

static bool ApplyIcon(HWND hwnd, const Engine::Internal::Image& image, HICON& bigIcon, HICON& smallIcon) {
	HICON newBig = CreateSizedIcon(image, GetSystemMetrics(SM_CXICON), GetSystemMetrics(SM_CYICON));
	HICON newSmall = CreateSizedIcon(image, GetSystemMetrics(SM_CXSMICON), GetSystemMetrics(SM_CYSMICON));
	if (!newBig || !newSmall) {
		if (newBig) DestroyIcon(newBig);
		if (newSmall) DestroyIcon(newSmall);
		return false;
	}

	SendMessageW(hwnd, WM_SETICON, ICON_BIG, reinterpret_cast<LPARAM>(newBig));
	SendMessageW(hwnd, WM_SETICON, ICON_SMALL, reinterpret_cast<LPARAM>(newSmall));

	if (bigIcon) DestroyIcon(bigIcon);
	if (smallIcon) DestroyIcon(smallIcon);
	bigIcon = newBig;
	smallIcon = newSmall;
	return true;
}

static POINT CenteredPosition(int windowWidth, int windowHeight) {
	MONITORINFO monitor = {};
	monitor.cbSize = sizeof(monitor);
	GetMonitorInfoW(MonitorFromPoint(POINT{ 0, 0 }, MONITOR_DEFAULTTOPRIMARY), &monitor);

	RECT work = monitor.rcWork;
	int workWidth = work.right - work.left;
	int workHeight = work.bottom - work.top;

	POINT position;
	position.x = work.left + (std::max)(0, (workWidth - windowWidth) / 2);
	position.y = work.top + (std::max)(0, (workHeight - windowHeight) / 2);
	return position;
}

namespace Engine {
	struct Window::Impl {
		HWND hwnd = nullptr;
		HICON bigIcon = nullptr;
		HICON smallIcon = nullptr;
		bool shouldClose = false;
	};

	Window::Window(int width, int height, const std::string& title) : m_Impl(std::make_unique<Impl>()) {
		s_Instance = this;
		RegisterWindowClass();

		DWORD style = WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU;
		RECT rect = { 0, 0, width, height };
		AdjustWindowRect(&rect, style, FALSE);

		int windowWidth = rect.right - rect.left;
		int windowHeight = rect.bottom - rect.top;
		POINT position = CenteredPosition(windowWidth, windowHeight);

		std::wstring wideTitle = ToWide(title);
		m_Impl->hwnd = CreateWindowExW(0, kClassName, wideTitle.c_str(), style,
			position.x, position.y,
			windowWidth, windowHeight,
			nullptr, nullptr, GetModuleHandleW(nullptr),
			&m_Impl->shouldClose);

		Internal::Image defaultIcon;
		if (Internal::Image_LoadFromMemory(Internal::kDefaultIcon, sizeof(Internal::kDefaultIcon), defaultIcon)) {
			ApplyIcon(m_Impl->hwnd, defaultIcon, m_Impl->bigIcon, m_Impl->smallIcon);
		}

		ShowWindow(m_Impl->hwnd, SW_SHOW);

		Internal::Renderer_Init(m_Impl->hwnd);
		Internal::Time_Init();
		SetTargetFps(static_cast<int>(DisplayMetrics.GetDisplayHz()));
	}

	Window::~Window() {
		s_Instance = nullptr;
		if (!m_Impl) return;

		if (m_Impl->hwnd) {
			DestroyWindow(m_Impl->hwnd);
			m_Impl->hwnd = nullptr;
		}
		if (m_Impl->bigIcon) {
			DestroyIcon(m_Impl->bigIcon);
			m_Impl->bigIcon = nullptr;
		}
		if (m_Impl->smallIcon) {
			DestroyIcon(m_Impl->smallIcon);
			m_Impl->smallIcon = nullptr;
		}
	}

	bool Window::ShouldClose() const {
		return m_Impl ? m_Impl->shouldClose : true;
	}

	void Window::PollEvents() {
		Internal::Time_BeginFrame();
		Internal::Input_BeginFrame();

		MSG msg;
		while (PeekMessageW(&msg, nullptr, 0, 0, PM_REMOVE)) {
			TranslateMessage(&msg);
			DispatchMessageW(&msg);
		}
	}

	int Window::GetWindowWidth() const {
		if (!m_Impl || !m_Impl->hwnd) return 0;
		RECT rect;
		GetClientRect(m_Impl->hwnd, &rect);
		return rect.right - rect.left;
	}

	int Window::GetWindowHeight() const {
		if (!m_Impl || !m_Impl->hwnd) return 0;
		RECT rect;
		GetClientRect(m_Impl->hwnd, &rect);
		return rect.bottom - rect.top;
	}

	void Window::SetBackgroundColor(const Color& color) {
		SetClearColor(color);
	}

	void Window::SetResizable(bool resizable) {
		if (!m_Impl || !m_Impl->hwnd) return;
		SetStyle(m_Impl->hwnd, WS_THICKFRAME | WS_MAXIMIZEBOX, resizable);
	}

	void Window::SetClosable(bool closable) {
		if (!m_Impl || !m_Impl->hwnd) return;
		HMENU menu = GetSystemMenu(m_Impl->hwnd, FALSE);
		EnableMenuItem(menu, SC_CLOSE, MF_BYCOMMAND | (closable ? MF_ENABLED : MF_GRAYED));
	}

	void Window::SetMiniaturizable(bool miniaturizable) {
		if (!m_Impl || !m_Impl->hwnd) return;
		SetStyle(m_Impl->hwnd, WS_MINIMIZEBOX, miniaturizable);
	}

	bool Window::IsResizable() const {
		if (!m_Impl || !m_Impl->hwnd) return false;
		return HasStyle(m_Impl->hwnd, WS_THICKFRAME);
	}

	bool Window::IsClosable() const {
		if (!m_Impl || !m_Impl->hwnd) return false;
		HMENU menu = GetSystemMenu(m_Impl->hwnd, FALSE);
		UINT state = GetMenuState(menu, SC_CLOSE, MF_BYCOMMAND);
		return (state & MF_GRAYED) == 0;
	}

	bool Window::IsMiniaturizable() const {
		if (!m_Impl || !m_Impl->hwnd) return false;
		return HasStyle(m_Impl->hwnd, WS_MINIMIZEBOX);
	}

	bool Window::SetIcon(const std::string filepath) {
		if (!m_Impl || !m_Impl->hwnd) return false;

		Internal::Image image;
		if (!Internal::Image_LoadFromFile(filepath, image) ||
			!ApplyIcon(m_Impl->hwnd, image, m_Impl->bigIcon, m_Impl->smallIcon)) {
			std::cout << "Could not set the icon!" << std::endl;
			return false;
		}
		return true;
	}

	Window::Window(Window&&) noexcept = default;
	Window& Window::operator=(Window&&) noexcept = default;
}
