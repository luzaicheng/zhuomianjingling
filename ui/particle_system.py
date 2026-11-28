# ui/particle_system.py
import pygame
import random

class Particle:
    def __init__(self, x, y, particle_type="heart"):
        self.x = x + random.uniform(-20, 20)
        self.y = y + random.uniform(-10, 10)
        self.vx = random.uniform(-40, 40)
        self.vy = random.uniform(-100, -60)
        self.lifetime = random.uniform(1.0, 1.5)
        self.max_lifetime = self.lifetime
        self.particle_type = particle_type
        self.size = random.uniform(6, 12)

        if particle_type == "heart":
            self.color = random.choice([(255, 100, 120), (255, 50, 80), (255, 150, 180)])
        elif particle_type == "gold":
            self.color = random.choice([(255, 215, 0), (255, 165, 0), (255, 250, 150)])
        else:
            self.color = random.choice([(100, 255, 120), (50, 200, 80), (150, 255, 180)])

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.lifetime -= dt
        self.vy += 30 * dt
        self.vx *= 0.95

    def draw(self, surface):
        if self.lifetime <= 0: return
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        size = max(1, int(self.size * (self.lifetime / self.max_lifetime)))

        surf = pygame.Surface((size * 3, size * 3), pygame.SRCALPHA)
        center = (size * 1.5, size * 1.5)

        if self.particle_type == "heart":
            r = size * 0.5
            pygame.draw.circle(surf, (*self.color, alpha), (center[0] - r * 0.8, center[1] - r * 0.5), r)
            pygame.draw.circle(surf, (*self.color, alpha), (center[0] + r * 0.8, center[1] - r * 0.5), r)
            points = [(center[0] - r * 1.6, center[1]), (center[0] + r * 1.6, center[1]), (center[0], center[1] + size * 1.2)]
            pygame.draw.polygon(surf, (*self.color, alpha), points)
        else:
            points = [
                (center[0], center[1] - size), (center[0] + size * 0.3, center[1] - size * 0.3),
                (center[0] + size, center[1]), (center[0] + size * 0.3, center[1] + size * 0.3),
                (center[0], center[1] + size), (center[0] - size * 0.3, center[1] + size * 0.3),
                (center[0] - size, center[1]), (center[0] - size * 0.3, center[1] - size * 0.3),
            ]
            pygame.draw.polygon(surf, (*self.color, alpha), points)
        surface.blit(surf, (self.x - center[0], self.y - center[1]))

class ParticleManager:
    def __init__(self): self.particles = []
    def spawn(self, x, y, particle_type="heart", count=5):
        for _ in range(count): self.particles.append(Particle(x, y, particle_type))
    def update(self, dt):
        for p in self.particles: p.update(dt)
        self.particles = [p for p in self.particles if p.lifetime > 0]
    def draw(self, surface):
        for p in self.particles: p.draw(surface)