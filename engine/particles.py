"""
engine/particles.py — Particle system and screen shake
"""
import pygame
import random
import math
from constants import (
    RED, ORANGE, YELLOW, WHITE, GREEN, CYAN, LIGHT_GRAY
)


class Particle:
    def __init__(self, x, y, color, vx=None, vy=None, life=35, size=4):
        self.x     = float(x)
        self.y     = float(y)
        self.color = color
        self.vx    = vx if vx is not None else random.uniform(-3, 3)
        self.vy    = vy if vy is not None else random.uniform(-4, 1)
        self.life  = life
        self.max   = life
        self.size  = size

    def update(self):
        self.x    += self.vx
        self.y    += self.vy
        self.vy   += 0.15      # gravity
        self.vx   *= 0.97      # drag
        self.life -= 1

    def draw(self, surf):
        alpha  = int(255 * self.life / self.max)
        radius = max(1, int(self.size * self.life / self.max))
        s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (radius, radius), radius)
        surf.blit(s, (int(self.x) - radius, int(self.y) - radius))


class ParticleSystem:
    def __init__(self):
        self.pool = []

    def _add(self, x, y, color, count,
             life_range=(20, 45), size_range=(2, 6),
             speed_range=(1, 4), angle_range=(0, math.pi * 2)):
        for _ in range(count):
            ang  = random.uniform(*angle_range)
            spd  = random.uniform(*speed_range)
            life = random.randint(*life_range)
            size = random.randint(*size_range)
            self.pool.append(Particle(
                x, y, color,
                vx=math.cos(ang) * spd,
                vy=math.sin(ang) * spd,
                life=life, size=size
            ))

    def explode(self, x, y, color=RED, count=20):
        self._add(x, y, color, count)

    def muzzle_flash(self, x, y):
        self._add(x, y, YELLOW, 10,
                  life_range=(8, 14), size_range=(2, 4), speed_range=(2, 7))

    def shield_burst(self, x, y):
        self._add(x, y, CYAN, 6,
                  life_range=(15, 25), size_range=(1, 3), speed_range=(1, 3))

    def heal_sparkle(self, x, y):
        self._add(x, y, GREEN, 10,
                  life_range=(20, 30), size_range=(2, 4),
                  speed_range=(0.5, 2),
                  angle_range=(math.pi * 1.1, math.pi * 1.9))

    def jump_dust(self, x, y):
        self._add(x, y, LIGHT_GRAY, 8,
                  life_range=(10, 20), size_range=(2, 4),
                  speed_range=(0.5, 2.5),
                  angle_range=(math.pi * 0.7, math.pi * 1.3))

    def charge_trail(self, x, y, color):
        self._add(x, y, color, 4,
                  life_range=(8, 15), size_range=(2, 4),
                  speed_range=(0.5, 1.5))

    def airstrike_explosion(self, x, y):
        self._add(x, y, ORANGE, 50,
                  life_range=(30, 60), size_range=(4, 10), speed_range=(2, 9))
        self._add(x, y, YELLOW, 30,
                  life_range=(20, 40), size_range=(2, 6), speed_range=(5, 12))
        self._add(x, y, WHITE,  20,
                  life_range=(10, 20), size_range=(3, 7), speed_range=(6, 15))

    def update(self):
        self.pool = [p for p in self.pool if p.life > 0]
        for p in self.pool:
            p.update()

    def draw(self, surf):
        for p in self.pool:
            p.draw(surf)


class ScreenShake:
    def __init__(self):
        self.intensity = 0
        self.remaining = 0

    def trigger(self, intensity=8, duration=15):
        self.intensity = max(self.intensity, intensity)
        self.remaining = max(self.remaining, duration)

    def get_offset(self):
        if self.remaining > 0:
            self.remaining -= 1
            return (
                random.randint(-self.intensity, self.intensity),
                random.randint(-self.intensity, self.intensity)
            )
        return (0, 0)
