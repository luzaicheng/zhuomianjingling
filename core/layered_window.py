# core/layered_window.py
import ctypes
import pygame
import win32api
import win32con
import win32gui
import win32ui
import numpy as np

WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_TOPMOST = 0x00000008
WS_EX_NOACTIVATE = 0x08000000
ULW_ALPHA = 0x00000002
AC_SRC_OVER = 0x00
AC_SRC_ALPHA = 0x01


class LayeredWindow:
    def __init__(self, width, height, title="Sprite", topmost=True):
        self.width = width
        self.height = height
        self.title = title
        self.topmost = topmost
        self.hwnd = None
        self._hinstance = win32api.GetModuleHandle(None)
        self._register_class()
        self._create_window()
        self._init_drawing()

    def _register_class(self):
        wc = win32gui.WNDCLASS()
        wc.hInstance = self._hinstance
        wc.lpszClassName = "ProjectSpriteV2"
        wc.style = win32con.CS_HREDRAW | win32con.CS_VREDRAW
        wc.hCursor = win32gui.LoadCursor(0, win32con.IDC_ARROW)
        wc.hbrBackground = 0
        wc.lpfnWndProc = self._wnd_proc
        try:
            win32gui.RegisterClass(wc)
        except:
            pass

    def _wnd_proc(self, hwnd, msg, wparam, lparam):
        if msg == win32con.WM_DESTROY:
            win32gui.PostQuitMessage(0)
            return 0
        return win32gui.DefWindowProc(hwnd, msg, wparam, lparam)

    def _create_window(self):
        ex_style = WS_EX_LAYERED | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW
        if self.topmost: ex_style |= WS_EX_TOPMOST
        self.hwnd = win32gui.CreateWindowEx(
            ex_style, "ProjectSpriteV2", self.title, win32con.WS_POPUP,
            0, 0, self.width, self.height, 0, 0, self._hinstance, None
        )
        win32gui.SetWindowPos(
            self.hwnd, win32con.HWND_TOPMOST if self.topmost else win32con.HWND_NOTOPMOST,
            0, 0, self.width, self.height, win32con.SWP_SHOWWINDOW | win32con.SWP_NOACTIVATE
        )

    def _init_drawing(self):
        self._screen_dc = win32gui.GetDC(0)
        self._mem_dc = win32ui.CreateDCFromHandle(self._screen_dc)
        self._buffer_dc = self._mem_dc.CreateCompatibleDC()
        self._bitmap = win32ui.CreateBitmap()
        self._bitmap.CreateCompatibleBitmap(self._mem_dc, self.width, self.height)
        self._buffer_dc.SelectObject(self._bitmap)

    def show(self):
        win32gui.ShowWindow(self.hwnd, win32con.SW_SHOW)

    def set_click_through(self, enable):
        ex_style = win32gui.GetWindowLong(self.hwnd, win32con.GWL_EXSTYLE)
        if enable:
            ex_style |= WS_EX_TRANSPARENT
        else:
            ex_style &= ~WS_EX_TRANSPARENT
        win32gui.SetWindowLong(self.hwnd, win32con.GWL_EXSTYLE, ex_style)
        win32gui.SetWindowPos(self.hwnd, 0, 0, 0, 0, 0,
                              win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOZORDER | win32con.SWP_FRAMECHANGED)

    def render(self, pygame_surface, x, y):
        data = pygame.image.tostring(pygame_surface, "BGRA")
        arr = np.frombuffer(data, dtype=np.uint8).reshape((self.height, self.width, 4)).astype(np.float32)
        b, g, r, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
        a_factor = a / 255.0
        arr[..., 0], arr[..., 1], arr[..., 2] = b * a_factor, g * a_factor, r * a_factor
        data = arr.astype(np.uint8).tobytes()

        gdi32 = ctypes.windll.gdi32
        gdi32.SetBitmapBits(self._bitmap.GetHandle(), len(data), data)

        win32gui.UpdateLayeredWindow(
            self.hwnd, self._screen_dc, (x, y), (self.width, self.height),
            self._buffer_dc.GetSafeHdc(), (0, 0), 0, (AC_SRC_OVER, 0, 255, AC_SRC_ALPHA), ULW_ALPHA
        )

    def destroy(self):
        try:
            win32gui.DestroyWindow(self.hwnd)
        except:
            pass
        try:
            self._buffer_dc.DeleteDC()
            self._mem_dc.DeleteDC()
            win32gui.ReleaseDC(0, self._screen_dc)
        except:
            pass