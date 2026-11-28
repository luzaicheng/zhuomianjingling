# entities/ball.py
import pygame
import random
import math
import config
import os
import numpy as np


class Ball:
    def __init__(self, x, y):
        self.radius = 30
        self.rect = pygame.Rect(0, 0, self.radius * 2, self.radius * 2)

        self.pos_x = float(x)
        self.pos_y = float(y)

        self.vx = random.choice([-1, 1]) * random.uniform(300, 500)
        self.vy = random.uniform(-600, -300)

        self.kick_cooldown = 0.0
        self.lifetime = 20.0
        self.is_dead = False

        self.surf = self._load_or_generate_ball_image()
        self._sync_rect()

    def _load_or_generate_ball_image(self):
        img_path = os.path.join("assets", "ball.png")

        if os.path.exists(img_path):
            img = pygame.image.load(img_path).convert_alpha()
            return pygame.transform.smoothscale(img, (self.radius * 2, self.radius * 2))

        print("[Ball] 未找到 assets/ball.png，正在后台生成高清排球图...")
        size = 512
        surf = pygame.Surface((size, size), pygame.SRCALPHA)

        pygame.draw.circle(surf, (65, 140, 230), (256, 256), 256)

        line_color = (255, 255, 255)
        line_w = 8
        pygame.draw.arc(surf, line_color, (256 - 180, 256 - 100, 360, 200), 0, math.pi, line_w)
        pygame.draw.arc(surf, line_color, (256 - 180, 256 - 100, 360, 200), math.pi, 2 * math.pi, line_w)

        pygame.draw.arc(surf, line_color, (256 - 100, 256 - 180, 200, 360), math.pi * 0.8, math.pi * 1.8, line_w)
        pygame.draw.arc(surf, line_color, (256 - 100, 256 - 180, 200, 360), math.pi * 1.8, math.pi * 2.8, line_w)

        mask = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(mask, (255, 255, 255), (256, 256), 256)
        surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        highlight = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.ellipse(highlight, (255, 255, 255, 150), (256 - 150, 256 - 180, 150, 80))
        highlight = pygame.transform.rotate(highlight, 30)
        surf.blit(highlight, (0, 0))

        # 👇 核心修复：确保 assets 文件夹存在，防止保存时闪退
        try:
            os.makedirs("assets", exist_ok=True)
            pygame.image.save(surf, img_path)
        except Exception as e:
            print(f"[Ball] 无法保存排球图片: {e}")

        return pygame.transform.smoothscale(surf, (self.radius * 2, self.radius * 2))

    def _sync_rect(self):
        self.rect.x = int(self.pos_x)
        self.rect.y = int(self.pos_y)

    def update(self, dt, screen_w, screen_h):
        if self.kick_cooldown > 0:
            self.kick_cooldown -= dt

        self.lifetime -= dt
        if self.lifetime <= 0:
            self.is_dead = True
            return

        self.vy += config.GRAVITY * 0.5 * dt
        self.vx *= 0.99
        self.vy *= 0.99

        self.pos_x += self.vx * dt
        self.pos_y += self.vy * dt

        if self.pos_x < 0:
            self.pos_x = 0
            self.vx = abs(self.vx) * 0.8
        elif self.pos_x + self.radius * 2 > screen_w:
            self.pos_x = screen_w - self.radius * 2
            self.vx = -abs(self.vx) * 0.8

        if self.pos_y < 0:
            self.pos_y = 0
            self.vy = abs(self.vy) * 0.8
        elif self.pos_y + self.radius * 2 > screen_h:
            self.pos_y = screen_h - self.radius * 2
            self.vy = -abs(self.vy) * 0.7
            self.vx *= 0.9

            if abs(self.vy) < 50: self.vy = 0
            if abs(self.vx) < 10: self.vx = 0

        self._sync_rect()

    def draw(self, screen):
        if self.is_dead: return

        if self.lifetime < 3.0:
            if int(self.lifetime * 10) % 2 == 0:
                screen.blit(self.surf, self.rect.topleft)
        else:
            screen.blit(self.surf, self.rect.topleft)