# entities/pet.py
import os
import pygame
import random
import config
from core.animation import AnimationPlayer
from systems.pet_ai import build_pet_fsm
from config import PET_START_X, PET_START_Y
from ui.speech_bubble import SpeechBubble
from ui.particle_system import ParticleManager


class PetEntity:
    def __init__(self, screen_w, screen_h):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.visual_h = 120
        self.faces = {}
        self.current_face = "normal"
        self.all_frame_sets = {}

        face_folder = os.path.join("assets", "pet", "faces")
        if os.path.exists(face_folder):
            for name in ["normal", "happy", "angry", "sleep", "surprised", "black"]:
                f_path = os.path.join(face_folder, f"face_{name}.png")
                if os.path.exists(f_path):
                    img = pygame.image.load(f_path).convert_alpha()
                    mask = pygame.mask.from_surface(img)
                    rect = mask.get_bounding_rects()[0]
                    img = img.subsurface(rect).copy()
                    w, h = img.get_size()
                    target_w = int(w * (self.visual_h / h))
                    img = pygame.transform.smoothscale(img, (target_w, self.visual_h))
                    self.faces[name] = img

        if not self.faces:
            surf = pygame.Surface((self.visual_h, self.visual_h), pygame.SRCALPHA)
            pygame.draw.rect(surf, (80, 200, 255), (0, 0, self.visual_h, self.visual_h), border_radius=20)
            self.faces["normal"] = surf

        def make_frames_for_face(face_name):
            composite = self.faces[face_name].copy()
            target_w, target_h = composite.get_size()
            canvas_w, canvas_h = int(target_w * 1.5), int(target_h * 1.5)

            def make_deformed_frame(scale_x=1.0, scale_y=1.0, angle=0.0, offset_y=0):
                fw, fh = int(target_w * scale_x), int(target_h * scale_y)
                surf = pygame.transform.smoothscale(composite, (max(1, fw), max(1, fh)))
                if angle != 0: surf = pygame.transform.rotate(surf, angle)
                frame = pygame.Surface((canvas_w, canvas_h), pygame.SRCALPHA)
                rect = surf.get_rect()
                rect.midbottom = (canvas_w // 2, canvas_h - 10 + offset_y)
                frame.blit(surf, rect.topleft)
                return frame

            return {
                "idle": [make_deformed_frame(scale_x=1.0, scale_y=1.0), make_deformed_frame(scale_x=1.08, scale_y=0.92),
                         make_deformed_frame(scale_x=0.95, scale_y=1.05),
                         make_deformed_frame(scale_x=1.0, scale_y=1.0)],
                "walk": [make_deformed_frame(angle=-5), make_deformed_frame(angle=5)],
                "drag": [make_deformed_frame(scale_x=0.85, scale_y=1.15, angle=-8)],
                "sleep": [make_deformed_frame(scale_x=1.05, scale_y=0.93, offset_y=4)],
            }

        for name in self.faces.keys():
            self.all_frame_sets[name] = make_frames_for_face(name)
        self.frame_sets = self.all_frame_sets["normal"]

        self.anim = AnimationPlayer(self.frame_sets["idle"], fps=4, loop=True)
        self.rect = self.anim.current_frame.get_rect()
        self.rect.centerx = PET_START_X
        self.rect.bottom = PET_START_Y

        self.vx, self.vy = 0.0, 0.0
        self.facing = 1
        self.dragging = False
        self._drag_offset = (0, 0)
        self.landing_timer = 0.0
        self.was_on_ground = True
        self.jump_cooldown = 0.0

        self.window_tracker = None
        self.on_ground = False
        self.current_platform = None
        self.ball = None  # 👈 绑定球

        self.fsm = build_pet_fsm()
        self.fsm.change("idle", self)
        self.bubble = SpeechBubble()
        self.particles = ParticleManager()

        self.affection = 50.0
        self.hunger = 100.0
        self.sleep = 100.0
        self.is_sleeping = False

    def set_face(self, face_name):
        if face_name in self.all_frame_sets and self.current_face != face_name:
            self.current_face = face_name
            self.frame_sets = self.all_frame_sets[face_name]
            self.fsm.change(self.fsm.current.name, self)

    def set_animation(self, name, fps=8):
        if name in self.frame_sets:
            self.anim.set_frames(self.frame_sets[name], fps=fps)
            self.rect.w = self.anim.current_frame.get_width()
            self.rect.h = self.anim.current_frame.get_height()

    def start_drag(self, mouse_pos):
        self.dragging = True
        self.vx = self.vy = 0
        self._drag_offset = (self.rect.x - mouse_pos[0], self.rect.y - mouse_pos[1])
        if not self.is_sleeping: self.fsm.change("drag", self)

    def update_drag(self, mouse_pos):
        if self.dragging:
            self.rect.x = mouse_pos[0] + self._drag_offset[0]
            self.rect.y = mouse_pos[1] + self._drag_offset[1]

    def end_drag(self):
        self.dragging = False
        if not self.is_sleeping:
            if config.DRAG_RELEASE_JUMP: self.vy = config.DRAG_RELEASE_JUMP_VY
            self.fsm.change("idle", self)

    def apply_physics(self, dt):
        if self.dragging: return
        self.rect.x += self.vx * dt
        if self.rect.left < 0:
            self.rect.left, self.vx, self.facing = 0, abs(self.vx), 1
        elif self.rect.right > self.screen_w:
            self.rect.right, self.vx, self.facing = self.screen_w, -abs(self.vx), -1

        self.vy += config.GRAVITY * dt
        if self.vy > config.MAX_FALL_SPEED: self.vy = config.MAX_FALL_SPEED
        self.rect.y += self.vy * dt

        self.on_ground = False
        if self.rect.top < 0:
            self.rect.top = 0
            if self.vy < 0: self.vy = 0

        if self.rect.bottom >= self.screen_h:
            self.rect.bottom = self.screen_h
            if not self.was_on_ground and self.vy > 300: self.landing_timer = 0.2
            self.vy = 0
            self.on_ground = True
            self.current_platform = None

        if self.window_tracker and self.vy >= 0:
            for (wl, wt, wr, wb) in self.window_tracker.get_surfaces():
                if self.rect.right > wl and self.rect.left < wr:
                    max_fall_this_frame = self.vy * dt
                    if self.rect.bottom >= wt and self.rect.bottom - max_fall_this_frame <= wt + 100:
                        self.rect.bottom = wt
                        if not self.was_on_ground and self.vy > 300: self.landing_timer = 0.2
                        self.vy = 0
                        self.on_ground = True
                        self.current_platform = (wl, wt, wr, wb)
                        break

        self.was_on_ground = self.on_ground

    def update(self, dt):
        if self.landing_timer > 0: self.landing_timer -= dt
        if self.jump_cooldown > 0: self.jump_cooldown -= dt

        if self.is_sleeping:
            self.vx = 0
            self.vy = 0
            if self.fsm.current.name != "sleep":
                self.fsm.change("sleep", self)
        else:
            self.fsm.update(self, dt)

        self.apply_physics(dt)
        self.anim.update(dt)
        self.bubble.update(dt)
        self.particles.update(dt)

    def draw(self, screen):
        frame = self.anim.current_frame
        if self.facing == -1: frame = pygame.transform.flip(frame, True, False)
        draw_rect = frame.get_rect()
        draw_rect.midbottom = self.rect.midbottom

        if self.landing_timer > 0:
            progress = self.landing_timer / 0.2
            scale_y = 0.7 + 0.3 * (1 - progress)
            scale_x = 1.3 - 0.3 * (1 - progress)
            frame = pygame.transform.smoothscale(frame,
                                                 (int(draw_rect.width * scale_x), int(draw_rect.height * scale_y)))
            draw_rect = frame.get_rect()
            draw_rect.midbottom = self.rect.midbottom

        screen.blit(frame, draw_rect.topleft)
        self.particles.draw(screen)
        head_y = self.rect.bottom - self.visual_h
        self.bubble.draw(screen, self.rect.centerx, head_y)