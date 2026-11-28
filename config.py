# config.py
"""全局配置"""
import os
import sys

WINDOW_FPS = 60
WINDOW_TOPMOST = True
WINDOW_SHOW_IN_TASKBAR = False

# 物理
GRAVITY = 1500.0
MAX_FALL_SPEED = 1200.0

# 宠物初始位置
PET_START_X = 800
PET_START_Y = 300

# 动画帧率
IDLE_FPS = 4
WALK_FPS = 8
SLEEP_FPS = 2
DRAG_FPS = 10

# 状态机
STATE_MIN_DURATION = {
    "idle": 3.0,
    "walk": 8.0,
    "sleep": 8.0,
}
STATE_TRANSITION_WEIGHTS = {
    "idle":  {"idle": 0.3, "walk": 0.6, "sleep": 0.1},
    "walk":  {"idle": 0.6, "walk": 0.3, "sleep": 0.1},
    "sleep": {"idle": 0.9, "walk": 0.1, "sleep": 0.0},
}

# 漫游
ROAM_SPEED = 100

# 拖拽
DRAG_RELEASE_JUMP = True
DRAG_RELEASE_JUMP_VY = -8

# ---- AI 大模型配置 ----
# API Key 三种填写方式,优先级从高到低:
#   1. 环境变量 ZHUOMIAN_API_KEY
#   2. 程序目录下的 api_key.txt(已在 .gitignore 中排除,不会被提交)
#   3. 直接修改下面的 AI_API_KEY
AI_API_KEY = ""
AI_API_BASE = "https://api.deepseek.com/v1"
# 模型名以开放平台当前文档为准:deepseek-chat 已于 2026-07-24 弃用,现使用 deepseek-flash
AI_MODEL = "deepseek-flash"
# 是否启用思考模式。桌宠闲聊不需要思维链,关闭可明显降低延迟
AI_ENABLE_THINKING = False


def _resolve_api_key():
    """按优先级读取 API Key,三种方式都未配置时返回空字符串。"""
    key = os.environ.get("ZHUOMIAN_API_KEY", "").strip()
    if key:
        return key
    base_dir = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) \
        else os.path.dirname(os.path.abspath(__file__))
    key_file = os.path.join(base_dir, "api_key.txt")
    if os.path.exists(key_file):
        try:
            with open(key_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        return line
        except OSError:
            pass
    return AI_API_KEY


AI_API_KEY = _resolve_api_key()

# ---- 宠物信息 ----
PET_NAME = "芙芙"