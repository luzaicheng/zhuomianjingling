# config.py
"""全局配置"""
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
AI_API_KEY = "sk-你的key"
AI_API_BASE = "https://api.deepseek.com/v1"
AI_MODEL = "deepseek-chat"

# ---- 宠物信息 ----
PET_NAME = "芙芙"