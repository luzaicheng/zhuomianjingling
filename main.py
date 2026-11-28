# main.py
import sys
import ctypes

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

import pygame
import win32api
import json
import time
import random
import os
import datetime
import threading
import queue

from config import WINDOW_FPS, WINDOW_TOPMOST
from core.layered_window import LayeredWindow
from entities.pet import PetEntity
from entities.ball import Ball
from systems.save_manager import SaveManager
from systems.system_monitor import SystemMonitor
from systems.window_tracker import WindowTracker
from systems.ai_brain import AIBrain
from ui.audio_manager import AudioManager
from ui.context_menu import ContextMenu
from ui.chat_window import ChatWindow


def load_dialogues():
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(base_dir, "dialogues.json")
    if os.path.exists(json_path):
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"click_quotes": ["戳我干嘛？"], "idle_quotes": ["好无聊啊。"]}


class GameApp:
    def __init__(self):
        pygame.init()
        info = pygame.display.Info()
        self.screen_w, self.screen_h = info.current_w, info.current_h
        pygame.display.set_mode((1, 1), pygame.NOFRAME)

        self.window = LayeredWindow(800, 600, "Sprite V2", topmost=WINDOW_TOPMOST)
        self.window.show()
        self.window.set_click_through(True)
        self.current_click_through = True

        self.clock = pygame.time.Clock()
        self.save_manager = SaveManager()
        self.audio_manager = AudioManager()
        self.monitor = SystemMonitor()
        self.tracker = WindowTracker()
        self.ai_brain = AIBrain()
        self.menu = ContextMenu(self.screen_w, self.screen_h, self.window.width, self.window.height)

        self.pet = PetEntity(self.screen_w, self.screen_h)
        self.pet.window_tracker = self.tracker
        self.ball = None
        self.pet.ball = None

        self.pet.affection = self.save_manager.data["affection"]
        self.pet.hunger = self.save_manager.data["hunger"]
        self.pet.sleep = self.save_manager.data["sleep"]

        self.dialogues = load_dialogues()
        self.canvas = pygame.Surface((self.screen_w, self.screen_h), pygame.SRCALPHA)

        self.click_lock_timer = 0.0
        self.last_save_time = time.time()
        self.chat_timer = 0.0
        self.last_milestone = int(self.pet.affection // 10)

        self.cam_x = self.pet.rect.centerx
        self.cam_y = self.pet.rect.centery

        # 队列用于跨线程通信
        self.to_ai_queue = queue.Queue()
        self.to_ui_queue = queue.Queue()
        self.chat_window = ChatWindow(self.to_ai_queue, self.to_ui_queue)
        self.is_ai_thinking = False

        today_weekday = str(datetime.datetime.now().weekday())
        startup_q = self.dialogues.get("startup_quotes", {})
        welcome_text = startup_q.get(today_weekday, "新的一天，你好呀！")
        self.pet.bubble.show(welcome_text, duration=4.0)

    def _request_ai_reply(self, user_text):
        context = ""
        if self.monitor.clipboard_event:
            context = f"主人最近复制了：{self.monitor.last_clipboard_text[:50]}"
        reply = self.ai_brain.chat(user_text, self.pet.affection, context)
        self.to_ui_queue.put(reply)
        self.pet.bubble.show(reply, duration=6.0)
        self.pet.set_face("happy")
        self.is_ai_thinking = False

    def run(self):
        prev_mouse_left = False
        prev_right = False
        is_holding = False
        press_pos = (0, 0)

        while True:
            dt = min(self.clock.tick(WINDOW_FPS) / 1000.0, 0.05)

            # 👇 刷新 Tkinter 窗口
            self.chat_window.update()

            if self.click_lock_timer > 0:
                self.click_lock_timer -= dt
            if not self.pet.bubble.is_active:
                self.chat_timer += dt

            # 👇 轮询聊天窗口发来的用户输入
            if not self.to_ai_queue.empty() and not self.is_ai_thinking:
                user_text = self.to_ai_queue.get()
                self.is_ai_thinking = True
                self.pet.bubble.show("让我想想...", duration=10.0)
                threading.Thread(target=self._request_ai_reply, args=(user_text,), daemon=True).start()

            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

            left_down = win32api.GetAsyncKeyState(0x01) & 0x8000 != 0
            right_down = win32api.GetAsyncKeyState(0x02) & 0x8000 != 0
            mx, my = win32api.GetCursorPos()

            win_x = int(self.cam_x - self.window.width // 2)
            win_y = int(self.cam_y - self.window.height // 2)
            in_pet = self.pet.rect.collidepoint(mx, my)

            if in_pet or self.pet.dragging or self.menu.is_open:
                if self.current_click_through:
                    self.window.set_click_through(False)
                    self.current_click_through = False
            else:
                if not self.current_click_through:
                    self.window.set_click_through(True)
                    self.current_click_through = True

            if self.menu.is_open:
                self.menu.update_hover(mx, my)

            if right_down and not prev_right:
                if self.menu.is_open:
                    self.menu.close()
                elif in_pet:
                    self.menu.open(mx, my)
            prev_right = right_down

            if left_down and not prev_mouse_left:
                if self.menu.is_open:
                    cmd = self.menu.handle_click(mx, my, self.pet)
                    if cmd == 1002:
                        self.pet.is_sleeping = True
                        self.pet.fsm.change("sleep", self.pet)
                        self.pet.bubble.show("Zzz... 呼噜...", duration=999999.0)
                        self.audio_manager.play("sleep")
                    elif cmd == 1004:
                        if self.pet.hunger < 100:
                            self.pet.hunger = min(100, self.pet.hunger + 40)
                            self.pet.affection = min(100, self.pet.affection + 5)
                            self.pet.bubble.show(random.choice(self.dialogues.get("feed_quotes", ["哇！好吃！"])),
                                                 duration=3.0)
                            self.audio_manager.play("eat")
                            self.pet.particles.spawn(self.pet.rect.centerx, self.pet.rect.top, "star", count=8)
                    elif cmd == 1005:
                        if not self.pet.is_sleeping:
                            self.pet.affection = min(100.0, round(self.pet.affection + 0.01, 2))
                            self.pet.bubble.show("嘿嘿，最喜欢主人了~", duration=3.0)
                            self.audio_manager.play("click")
                            self.pet.particles.spawn(self.pet.rect.centerx, self.pet.rect.top, "heart", count=8)
                    elif cmd == 1006:
                        if not self.ball:
                            self.ball = Ball(self.pet.rect.centerx, self.pet.rect.top - 50)
                            self.pet.ball = self.ball
                    elif cmd == 1007:
                        self.chat_window.show()
                    elif cmd == 1003:
                        pygame.quit()
                        sys.exit()
                else:
                    if in_pet:
                        press_pos, is_holding = (mx, my), True
                        if not self.pet.is_sleeping and self.click_lock_timer <= 0:
                            self.click_lock_timer = 0.3
                            self.chat_timer = 0.0
                            self.pet.affection = min(100.0, round(self.pet.affection + 0.01, 2))
                            self.audio_manager.play("click")
                            self.pet.particles.spawn(self.pet.rect.centerx, self.pet.rect.top, "heart", count=4)
                    elif self.ball and self.ball.rect.collidepoint(mx, my):
                        if self.ball.kick_cooldown <= 0:
                            dx = self.ball.rect.centerx - mx
                            dy = self.ball.rect.centery - my
                            dist = max(1, (dx ** 2 + dy ** 2) ** 0.5)
                            self.ball.vx = (dx / dist) * 1000
                            self.ball.vy = (dy / dist) * 1000 - 200
                            self.ball.kick_cooldown = 0.2
                            self.audio_manager.play("click")

            elif left_down and prev_mouse_left:
                if is_holding and not self.menu.is_open:
                    if not self.pet.dragging and ((mx - press_pos[0]) ** 2 + (my - press_pos[1]) ** 2) ** 0.5 > 5:
                        self.pet.start_drag(press_pos)
                    if self.pet.dragging:
                        self.pet.update_drag((mx, my))
            elif not left_down and prev_mouse_left:
                is_holding = False
                if self.pet.dragging:
                    self.pet.end_drag()

            prev_mouse_left = left_down

            # 逻辑更新
            if self.pet.is_sleeping:
                self.pet.sleep = min(100, self.pet.sleep + 1.5 * dt)
                if self.pet.sleep >= 100:
                    self.pet.is_sleeping = False
                    self.pet.fsm.change("idle", self.pet)
                    self.pet.bubble.show(random.choice(self.dialogues.get("wake_up_quotes", ["睡饱啦！"])), duration=3.0)

            if self.pet.sleep < 5 and not self.pet.is_sleeping:
                self.pet.is_sleeping = True
                self.pet.fsm.change("sleep", self.pet)
                self.pet.bubble.show("Zzz...", duration=999999.0)

            self.pet.hunger = max(0, self.pet.hunger - 0.0003 * dt * 60)
            if not self.pet.is_sleeping:
                self.pet.sleep = max(0, self.pet.sleep - 0.0002 * dt * 60)

            self.tracker.update(dt)
            if self.ball:
                self.ball.update(dt, self.screen_w, self.screen_h)
                if self.ball.is_dead:
                    self.ball = None
                    self.pet.ball = None
                    self.pet.vx = 0
                    self.pet.vy = 0
                    self.pet.fsm.change("idle", self.pet)

            self.pet.update(dt)
            self.monitor.update(dt)

            # ==========================================
            # 👇 核心补全：读心术与场景感知（之前丢失的代码）
            # ==========================================
            if not self.pet.bubble.is_active and not self.pet.dragging and not self.pet.is_sleeping and not self.is_ai_thinking:
                sys_q = self.dialogues.get("system_quotes", {})
                context_q = self.dialogues.get("context_quotes", {})

                if getattr(self.monitor, "context_change", False):
                    self.monitor.context_change = False
                    ctx = self.monitor.current_context
                    quotes = context_q.get(ctx, [])
                    if quotes:
                        if ctx == "browser":
                            self.pet.set_face("surprised")
                            self.pet.particles.spawn(self.pet.rect.centerx, self.pet.rect.top, "gold", count=10)
                            self.audio_manager.play("click")
                        elif ctx == "chat":
                            self.pet.set_face("happy")
                            self.pet.particles.spawn(self.pet.rect.centerx, self.pet.rect.top, "heart", count=5)
                        self.pet.bubble.show(random.choice(quotes), duration=3.5)
                        self.monitor.context_cooldown = 15.0
                elif getattr(self.monitor, "clipboard_change", False):
                    self.monitor.clipboard_change = False
                    event_type = self.monitor.clipboard_event
                    quotes = context_q.get(f"clipboard_{event_type}", [])
                    if quotes:
                        self.pet.set_face("surprised")
                        self.pet.particles.spawn(self.pet.rect.centerx, self.pet.rect.top, "star", count=8)
                        self.pet.bubble.show(random.choice(quotes), duration=3.5)
                        self.monitor.clipboard_cooldown = 20.0
                elif self.monitor.is_night_owl:
                    self.pet.bubble.show(sys_q.get("night_owl", "快睡觉！"), duration=4.0)
                    self.monitor.time_event_cooldown = 3600
                elif self.monitor.is_typing:
                    self.pet.bubble.show(sys_q.get("typing", "打字好快呀！"), duration=3.0)
                    self.monitor.type_cooldown = 60.0
                elif self.chat_timer > 25.0:
                    idle_q = self.dialogues.get("idle_quotes", ["好无聊啊。"])
                    self.pet.bubble.show(random.choice(idle_q), duration=4.0)
                    self.chat_timer = 0.0
            # ==========================================

            # 表情切换
            if self.pet.is_sleeping:
                self.pet.set_face("sleep")
            elif self.pet.dragging:
                self.pet.set_face("surprised")
            elif self.pet.affection < 10 or self.pet.hunger < 30:
                self.pet.set_face("angry")
            elif self.pet.bubble.is_active:
                if self.pet.current_face not in ["surprised", "angry"]: self.pet.set_face("happy")
            elif self.pet.affection >= 100:
                self.pet.set_face("black")
            else:
                self.pet.set_face("normal")

            if time.time() - self.last_save_time > 30:
                self.save_manager.save(self.pet.affection, self.pet.hunger, self.pet.sleep)
                self.last_save_time = time.time()

            # 渲染
            self.canvas.fill((0, 0, 0, 0))
            if self.ball:
                self.ball.draw(self.canvas)
            self.pet.draw(self.canvas)

            if self.pet.dragging:
                self.cam_x = self.pet.rect.centerx
                self.cam_y = self.pet.rect.centery
            else:
                target_cam_x = self.pet.rect.centerx
                target_cam_y = self.pet.rect.centery
                if self.ball:
                    mid_x = (self.pet.rect.centerx + self.ball.rect.centerx) / 2
                    mid_y = (self.pet.rect.centery + self.ball.rect.centery) / 2
                    self.cam_x += (mid_x - self.cam_x) * 0.1
                    self.cam_y += (mid_y - self.cam_y) * 0.1
                else:
                    self.cam_x += (target_cam_x - self.cam_x) * 0.1
                    self.cam_y += (target_cam_y - self.cam_y) * 0.1

            win_x = int(self.cam_x - self.window.width // 2)
            win_y = int(self.cam_y - self.window.height // 2)

            sub_surf = pygame.Surface((self.window.width, self.window.height), pygame.SRCALPHA)
            sub_surf.blit(self.canvas, (-win_x, -win_y))

            self.menu.draw(sub_surf, self.pet, win_x, win_y)

            self.window.render(sub_surf, win_x, win_y)


if __name__ == "__main__":
    app = GameApp()
    app.run()