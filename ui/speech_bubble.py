# ui/speech_bubble.py
import pygame
import math
import random
import os


class SpeechBubble:
    def __init__(self):
        self.text = ""
        self.timer = 0.0
        self.show_time = 3.0
        self.is_active = False

        # 👇 加载刚才放进去的字体
        font_path = os.path.join("assets", "game_font.ttf")
        if os.path.exists(font_path):
            self.font = pygame.font.Font(font_path, 22)  # 使用22号字体
        else:
            # 如果没找到，回退到系统黑体
            self.font = pygame.font.SysFont("simhei", 24, bold=True)

        self.max_width = 650

        self.color_palette = [
            (45, 45, 50),  # 极简炭黑
            (85, 110, 135),  # 高级雾霾蓝
            (130, 80, 75),  # 复古砖红
            (60, 90, 60),  # 沉静墨绿
        ]
        self.current_color = self.color_palette[0]

    def show(self, text, duration=3.0):
        # 👇 这里直接赋值，千万不要用正则过滤，否则颜文字就没了
        self.text = text
        self.show_time = duration
        self.timer = duration
        self.is_active = True
        self.current_color = random.choice(self.color_palette)

    def update(self, dt):
        if self.is_active:
            self.timer -= dt
            if self.timer <= 0:
                self.is_active = False

    def draw(self, screen, anchor_x, anchor_y):
        if not self.is_active:
            return

        alpha = 255
        if self.timer < 0.5:
            alpha = int(255 * (self.timer / 0.5))

        float_offset = math.sin(self.timer * 5) * 4

        # 处理自动换行
        lines = []
        current_line = ""
        for char in self.text:
            test_line = current_line + char
            if self.font.size(test_line)[0] <= self.max_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = char
        if current_line:
            lines.append(current_line)

        line_height = self.font.get_linesize()
        total_height = len(lines) * line_height

        start_y = anchor_y - 10 + float_offset - total_height

        for i, line in enumerate(lines):
            text_surf = self.font.render(line, True, self.current_color)
            text_surf.set_alpha(alpha)

            text_rect = text_surf.get_rect()
            text_x = anchor_x - text_rect.width // 2
            text_y = start_y + i * line_height

            # 发光阴影
            shadow_surf = self.font.render(line, True, (255, 255, 255))
            shadow_surf.set_alpha(int(alpha * 0.7))

            offsets = [(-1, 0), (1, 0), (0, -1), (0, 1)]
            for dx, dy in offsets:
                screen.blit(shadow_surf, (text_x + dx, text_y + dy))

            screen.blit(text_surf, (text_x, text_y))