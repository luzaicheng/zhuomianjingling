# systems/window_tracker.py
import win32gui
import win32con
import win32api


class WindowTracker:
    def __init__(self):
        self.ignore_classes = {
            "Progman", "WorkerW", "Shell_TrayWnd",
            "ProjectSpriteV2", "Button", "#32768"
        }
        self.cached_windows = []
        self.update_timer = 0.0
        self.screen_w = win32api.GetSystemMetrics(0)
        self.screen_h = win32api.GetSystemMetrics(1)

    def update(self, dt):
        self.update_timer += dt
        if self.update_timer >= 0.5:
            self._scan_windows()
            self.update_timer = 0.0

    def _scan_windows(self):
        self.cached_windows = []

        def enum_callback(hwnd, _):
            if win32gui.IsWindowVisible(hwnd) and not win32gui.IsIconic(hwnd):
                class_name = win32gui.GetClassName(hwnd)
                if class_name not in self.ignore_classes:
                    if win32gui.GetParent(hwnd) != 0: return True
                    style = win32gui.GetWindowLong(hwnd, win32con.GWL_STYLE)
                    if not (style & win32con.WS_CAPTION): return True

                    rect = win32gui.GetWindowRect(hwnd)
                    w_width = rect[2] - rect[0]
                    w_height = rect[3] - rect[1]

                    # 👇 核心修复：只要不是全屏透明层，哪怕占屏幕 80% 也认！
                    if 150 < w_width < self.screen_w * 0.9 and 150 < w_height < self.screen_h * 0.85:
                        self.cached_windows.append((rect[0], rect[1], rect[2], rect[3]))
            return True

        win32gui.EnumWindows(enum_callback, None)

    def get_surfaces(self):
        return self.cached_windows