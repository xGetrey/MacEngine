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
#include <windows.h>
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

namespace Engine {
	struct Window::Impl {
		HWND hwnd = nullptr;
		bool shouldClose = false;
	};

	Window::Window(int width, int height, const std::string& title) : m_Impl(std::make_unique<Impl>()) {
		s_Instance = this;
		RegisterWindowClass();

		DWORD style = WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU;
		RECT rect = { 0, 0, width, height };
		AdjustWindowRect(&rect, style, FALSE);

		std::wstring wideTitle = ToWide(title);
		m_Impl->hwnd = CreateWindowExW(0, kClassName, wideTitle.c_str(), style,
			CW_USEDEFAULT, CW_USEDEFAULT,
			rect.right - rect.left, rect.bottom - rect.top,
			nullptr, nullptr, GetModuleHandleW(nullptr),
			&m_Impl->shouldClose);

		ShowWindow(m_Impl->hwnd, SW_SHOW);

		Internal::Renderer_Init(m_Impl->hwnd);
		Internal::Time_Init();
		SetTargetFps(static_cast<int>(DisplayMetrics.GetDisplayHz()));
	}

	Window::~Window() {
		s_Instance = nullptr;
		if (m_Impl && m_Impl->hwnd) {
			DestroyWindow(m_Impl->hwnd);
			m_Impl->hwnd = nullptr;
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
		(void)closable;
	}

	void Window::SetMiniaturizable(bool miniaturizable) {
		(void)miniaturizable;
	}

	bool Window::IsResizable() const {
		if (!m_Impl || !m_Impl->hwnd) return false;
		return HasStyle(m_Impl->hwnd, WS_THICKFRAME);
	}

	bool Window::IsClosable() const {
		return false;
	}

	bool Window::IsMiniaturizable() const {
		return false;
	}

	bool Window::SetIcon(const std::string filepath) {
		(void)filepath;
		return false;
	}

	Window::Window(Window&&) noexcept = default;
	Window& Window::operator=(Window&&) noexcept = default;
}
