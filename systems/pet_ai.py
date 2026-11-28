# systems/pet_ai.py
import random
import math
from core.state_machine import State, StateMachine
import config


class IdleState(State):
    def __init__(self):
        super().__init__("idle")

    def on_enter(self, pet):
        super().on_enter(pet)
        if pet:
            pet.set_animation("idle", config.IDLE_FPS)
            pet.vx = 0
            pet.vy = 0  # 强行停止跳跃

    def update(self, pet, dt):
        super().update(self, dt)

        # 只有附近真的有球，才去追
        if pet.ball and abs(pet.rect.centerx - pet.ball.rect.centerx) < 600:
            pet.fsm.change("chase", pet)
            return

        # 正常发呆时偶尔跳一下，但如果在球消失的地方，稍微克制一下
        self._try_jump(pet)

        if self.duration >= config.STATE_MIN_DURATION["idle"]:
            weights = config.STATE_TRANSITION_WEIGHTS["idle"]
            choice = random.choices(list(weights.keys()), weights=list(weights.values()))[0]
            pet.fsm.change(choice, pet)

    def _try_jump(self, pet):
        if pet.jump_cooldown > 0 or not pet.on_ground or pet.vy < 0: return
        if pet.window_tracker:
            for (wl, wt, wr, wb) in pet.window_tracker.get_surfaces():
                if pet.current_platform == (wl, wt, wr, wb): continue
                height_diff = pet.rect.bottom - wt
                if pet.rect.right > wl and pet.rect.left < wr:
                    if 10 < height_diff < 900:
                        jump_power = math.sqrt(2 * 1500 * height_diff) * 1.05
                        pet.vy = -max(900, min(jump_power, 2200))
                        pet.on_ground = False
                        pet.jump_cooldown = 2.0
                        break


class WalkState(State):
    def __init__(self):
        super().__init__("walk")

    def on_enter(self, pet):
        super().on_enter(pet)
        if pet:
            pet.set_animation("walk", config.WALK_FPS)
            if pet.current_platform:
                wl, wt, wr, wb = pet.current_platform
                self.target_x = random.randint(wl + 20, wr - 20)
            else:
                self.target_x = random.randint(100, pet.screen_w - 100)

    def update(self, pet, dt):
        super().update(self, dt)
        if pet.ball and abs(pet.rect.centerx - pet.ball.rect.centerx) < 600:
            pet.fsm.change("chase", pet)
            return

        dx = self.target_x - pet.rect.centerx
        if abs(dx) > 20:
            pet.vx = (dx / abs(dx)) * config.ROAM_SPEED
            pet.facing = 1 if pet.vx > 0 else -1
        else:
            if pet.current_platform:
                wl, wt, wr, wb = pet.current_platform
                if random.random() < 0.8 and wr - wl > 100:
                    self.target_x = random.randint(wl + 30, wr - 30)
                else:
                    self.target_x = wr + 50 if pet.facing == 1 else wl - 50
            else:
                self.target_x = random.randint(100, pet.screen_w - 100)

        self._try_jump(pet)
        if self.duration >= config.STATE_MIN_DURATION["walk"]:
            weights = config.STATE_TRANSITION_WEIGHTS["walk"]
            choice = random.choices(list(weights.keys()), weights=list(weights.values()))[0]
            pet.fsm.change(choice, pet)

    def _try_jump(self, pet):
        if pet.jump_cooldown > 0 or not pet.on_ground or pet.vy < 0: return
        if pet.window_tracker:
            for (wl, wt, wr, wb) in pet.window_tracker.get_surfaces():
                if pet.current_platform == (wl, wt, wr, wb): continue
                height_diff = pet.rect.bottom - wt
                if pet.rect.right > wl and pet.rect.left < wr:
                    if 10 < height_diff < 900:
                        jump_power = math.sqrt(2 * 1500 * height_diff) * 1.05
                        pet.vy = -max(900, min(jump_power, 2200))
                        pet.on_ground = False
                        pet.jump_cooldown = 2.0
                        break


class ChaseState(State):
    def __init__(self):
        super().__init__("chase")

    def on_enter(self, pet):
        super().on_enter(pet)
        pet.set_animation("walk", config.WALK_FPS + 4)

    def update(self, pet, dt):
        super().update(self, dt)

        # 👇 终极防晃：只要球没了，立刻清空速度、回到发呆
        if not pet.ball:
            pet.vx = 0
            pet.fsm.change("idle", pet)
            return

        dx = pet.ball.rect.centerx - pet.rect.centerx
        if abs(dx) > 30:
            pet.vx = (dx / abs(dx)) * (config.ROAM_SPEED + 80)
            pet.facing = 1 if pet.vx > 0 else -1
        else:
            pet.vx = 0  # 靠近球时停下，准备踢

        if pet.rect.colliderect(pet.ball.rect.inflate(-10, -10)):
            if pet.ball.kick_cooldown <= 0:
                pet.ball.vx = (1 if dx > 0 else -1) * random.uniform(400, 800)
                pet.ball.vy = -random.uniform(300, 600)
                pet.vx = -pet.ball.vx * 0.5
                pet.ball.kick_cooldown = 0.5
                if random.random() < 0.1:
                    pet.bubble.show("看我无敌飞踢！", duration=2.0)


class SleepState(State):
    def __init__(self):
        super().__init__("sleep")

    def on_enter(self, pet):
        super().on_enter(pet)
        if pet:
            pet.set_animation("sleep", config.SLEEP_FPS)
            pet.vx = 0
            pet.vy = 0

    def update(self, pet, dt):
        super().update(self, dt)
        if self.duration >= config.STATE_MIN_DURATION["sleep"]:
            weights = config.STATE_TRANSITION_WEIGHTS["sleep"]
            choice = random.choices(list(weights.keys()), weights=list(weights.values()))[0]
            pet.fsm.change(choice, pet)


class DragState(State):
    def __init__(self): super().__init__("drag")

    def on_enter(self, pet):
        super().on_enter(pet)
        if pet: pet.set_animation("drag", config.DRAG_FPS)

    def update(self, pet, dt): super().update(self, dt)


def build_pet_fsm():
    fsm = StateMachine()
    fsm.add_state(IdleState())
    fsm.add_state(WalkState())
    fsm.add_state(SleepState())
    fsm.add_state(DragState())
    fsm.add_state(ChaseState())
    fsm.set_initial("idle")
    return fsm