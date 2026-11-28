# systems/system_monitor.py
import time
import win32api
import win32gui
import win32clipboard
import datetime
import psutil


class SystemMonitor:
    def __init__(self):
        self.last_mouse_pos = win32api.GetCursorPos()
        self.last_active_time = time.time()
        self.is_typing = False
        self.is_idle = False
        self.type_cooldown = 0.0
        self.idle_cooldown = 0.0
        self.time_event_cooldown = 0.0
        self.hw_cooldown = 0.0
        self.last_hour = datetime.datetime.now().hour
        self.last_date = datetime.datetime.now().day
        self._cpu_timer = 0.0
        self.is_cpu_hot = False

        # 初始化读心术状态
        self.last_window_title = ""
        self.last_clipboard_text = ""
        self.context_cooldown = 0.0
        self.clipboard_cooldown = 0.0
        self._clip_timer = 0.0
        self.current_context = None
        self.clipboard_event = None

        # 👇 核心修复：在初始化时就定义这两个状态，防止报错
        self.context_change = False
        self.clipboard_change = False

    def update(self, dt):
        now = datetime.datetime.now()
        current_mouse_pos = win32api.GetCursorPos()

        if current_mouse_pos != self.last_mouse_pos:
            self.last_mouse_pos = current_mouse_pos
            self.last_active_time = time.time()

        typing_detected = False
        for key in [0x41, 0x42, 0x43, 0x44, 0x45, 0x53, 0x57, 0x20, 0x0D]:
            if win32api.GetAsyncKeyState(key) & 0x8000:
                typing_detected = True
                break
        if typing_detected:
            self.last_active_time = time.time()

        if self.type_cooldown > 0: self.type_cooldown -= dt
        if self.idle_cooldown > 0: self.idle_cooldown -= dt
        if self.time_event_cooldown > 0: self.time_event_cooldown -= dt
        if self.hw_cooldown > 0: self.hw_cooldown -= dt
        if self.context_cooldown > 0: self.context_cooldown -= dt
        if self.clipboard_cooldown > 0: self.clipboard_cooldown -= dt

        self.is_typing = typing_detected and self.type_cooldown <= 0
        self.is_idle = (time.time() - self.last_active_time > 120.0) and self.idle_cooldown <= 0

        self.is_night_owl = (now.hour >= 23 or now.hour < 5) and self.time_event_cooldown <= 0
        self.is_new_hour = (now.hour != self.last_hour) and self.time_event_cooldown <= 0
        self.last_hour = now.hour
        self.is_friday = (now.weekday() == 4 and now.hour >= 18) and self.time_event_cooldown <= 0
        self.is_lunch_time = (now.hour == 12 and now.minute < 30) and self.time_event_cooldown <= 0

        self._cpu_timer += dt
        if self._cpu_timer > 5.0:
            self.is_cpu_hot = (psutil.cpu_percent(interval=None) > 80.0) and self.hw_cooldown <= 0
            self._cpu_timer = 0.0

        # 👇 窗口标题监听
        self.context_change = False
        try:
            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd).lower()

            if title and title != "project sprite v2" and title != self.last_window_title:
                self.last_window_title = title

                if any(k in title for k in ["visual studio", "pycharm", "idea", "notepad", "sublime", "cursor"]):
                    self.current_context = "coding"
                elif any(k in title for k in
                         ["bilibili", "哔哩哔哩", "youtube", "chrome", "edge", "firefox", "微博", "知乎", "抖音"]):
                    self.current_context = "browser"
                elif any(k in title for k in ["微信", "qq", "telegram", "discord", "feishu", "飞书", "钉钉"]):
                    self.current_context = "chat"
                else:
                    self.current_context = None

                if self.current_context and self.context_cooldown <= 0:
                    self.context_change = True
        except:
            pass

        # 👇 剪贴板监听（加入 finally 保证安全释放）
        self.clipboard_change = False
        self._clip_timer += dt
        if self._clip_timer > 1.0:
            self._clip_timer = 0.0
            try:
                win32clipboard.OpenClipboard()
                if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_UNICODETEXT):
                    text = win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
                    if text and text != self.last_clipboard_text:
                        self.last_clipboard_text = text

                        if text.startswith("http://") or text.startswith("https://"):
                            self.clipboard_event = "link"
                        elif len(text) > 20:
                            self.clipboard_event = "text"
                        else:
                            self.clipboard_event = None  # 👈 修复：短文本直接忽略

                        if self.clipboard_event and self.clipboard_cooldown <= 0:
                            self.clipboard_change = True
            except Exception:
                pass
            finally:
                # 👇 核心修复：无论如何，必须解锁剪贴板！
                try:
                    win32clipboard.CloseClipboard()
                except Exception:
                    pass