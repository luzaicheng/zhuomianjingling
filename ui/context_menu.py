# ui/context_menu.py
import pygame


class ContextMenu:
    def __init__(self, screen_w, screen_h, window_w, window_h):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.window_w = window_w  # 局部窗口宽度
        self.window_h = window_h  # 局部窗口高度
        self.is_open = False
        self.rect = pygame.Rect(0, 0, 200, 310)
        self.hovered_index = -1

        # 使用微软雅黑，不加粗，显得精致
        try:
            self.font = pygame.font.SysFont("microsoftyahei", 15, bold=False)
        except:
            self.font = pygame.font.SysFont("simhei", 15, bold=False)

        self.items = [
            (1005, "好感度"),
            (1004, "饱腹度"),
            (1002, "睡眠度"),
            ("sep", ""),
            (1007, "和我聊天"),
            (1006, "扔个球"),
            (1003, "退出软件")
        ]
        self.item_h = 38

    def open(self, x, y):
        self.is_open = True
        if x + self.rect.width > self.screen_w:
            x -= self.rect.width
        if y + self.rect.height > self.screen_h:
            y -= self.rect.height
        self.rect.topleft = (x, y)
        self.hovered_index = -1

    def close(self):
        self.is_open = False
        self.hovered_index = -1

    def update_hover(self, mx, my):
        if not self.is_open: return
        if not self.rect.collidepoint(mx, my):
            self.hovered_index = -1
            return
        local_y = my - self.rect.y - 10
        index = local_y // self.item_h
        if 0 <= index < len(self.items):
            self.hovered_index = index if self.items[index][0] != "sep" else -1
        else:
            self.hovered_index = -1

    def handle_click(self, mx, my, pet):
        if not self.is_open: return -1
        if not self.rect.collidepoint(mx, my):
            self.close()
            return -1
        local_y = my - self.rect.y - 10
        index = local_y // self.item_h
        if 0 <= index < len(self.items):
            item_id = self.items[index][0]
            if item_id != "sep":
                self.close()
                return item_id
        return -1

    def draw(self, screen, pet, win_x, win_y):
        if not self.is_open: return

        # 计算在局部窗口的相对位置
        local_x = self.rect.x - win_x
        local_y = self.rect.y - win_y

        # 👇 核心修复：硬性锁死在窗口内，绝不切边！
        local_x = max(10, min(local_x, self.window_w - self.rect.width - 10))
        local_y = max(10, min(local_y, self.window_h - self.rect.height - 10))

        menu_surf = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)

        # 👇 全新高级毛玻璃拟物风格
        pygame.draw.rect(menu_surf, (250, 250, 252, 230), (0, 0, self.rect.width, self.rect.height), border_radius=16)
        pygame.draw.rect(menu_surf, (220, 225, 235, 255), (0, 0, self.rect.width, self.rect.height), width=2,
                         border_radius=16)

        y_offset = 12
        for i, (item_id, text) in enumerate(self.items):
            if item_id == "sep":
                pygame.draw.line(menu_surf, (200, 205, 215), (15, y_offset + self.item_h // 2),
                                 (self.rect.width - 15, y_offset + self.item_h // 2), 1)
                y_offset += self.item_h
                continue

            # 悬停效果
            if i == self.hovered_index:
                pygame.draw.rect(menu_surf, (230, 235, 245, 255),
                                 (8, y_offset - 2, self.rect.width - 16, self.item_h - 4), border_radius=8)

            text_color = (60, 65, 75)

            if item_id in [1005, 1004, 1002]:
                val = 0
                color = (0, 0, 0)
                if item_id == 1005:
                    val = pet.affection
                    color = (255, 100, 120)  # 樱花粉
                elif item_id == 1004:
                    val = pet.hunger
                    color = (100, 200, 120)  # 薄荷绿
                elif item_id == 1002:
                    val = pet.sleep
                    color = (100, 150, 255)  # 天空蓝

                # 左边文字
                text_surf = self.font.render(text, True, text_color)
                menu_surf.blit(text_surf, (16, y_offset + 8))

                # 右边百分比
                val_surf = self.font.render(f"{val:.0f}%", True, (120, 125, 135))
                menu_surf.blit(val_surf, (self.rect.width - 50, y_offset + 8))

                # 中间彩色进度条
                bar_x = 70
                bar_w = 60
                bar_h = 6
                bar_y = y_offset + 14

                # 背景槽
                pygame.draw.rect(menu_surf, (220, 225, 235), (bar_x, bar_y, bar_w, bar_h), border_radius=3)
                # 进度填充
                fill_w = int((val / 100.0) * bar_w)
                if fill_w > 0:
                    pygame.draw.rect(menu_surf, color, (bar_x, bar_y, fill_w, bar_h), border_radius=3)

            else:
                text_surf = self.font.render(text, True, text_color)
                menu_surf.blit(text_surf, (16, y_offset + 8))

            y_offset += self.item_h

        screen.blit(menu_surf, (local_x, local_y))