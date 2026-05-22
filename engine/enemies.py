"""
engine/enemies.py — Enemy sprite class with 3 enemy types
"""
import pygame
import random
import math
import os
from constants import (
    RED, ORANGE, DARK_RED, HEALTH_G, HEALTH_Y, HEALTH_R,
    DARK, SCREEN_WIDTH, SCREEN_HEIGHT, ASSETS_DIR
)


def _load_image(filename, fallback_color, size=(50, 50)):
    path = os.path.join(ASSETS_DIR, filename)
    try:
        img = pygame.image.load(path)
        img = img.convert_alpha() if filename.endswith(".png") else img.convert()
        return pygame.transform.scale(img, size)
    except Exception:
        surf = pygame.Surface(size, pygame.SRCALPHA)
        surf.fill(fallback_color)
        return surf


class Enemy(pygame.sprite.Sprite):
    def __init__(self, wave=1):
        super().__init__()
        self.wave  = wave
        self.etype = self._roll()
        self._configure()
        self.rect.x = random.randint(60, SCREEN_WIDTH - 60)
        self.rect.y = random.randint(-80, -20)
        self.flash  = 0

    def _roll(self):
        if self.wave < 3:
            weights = [80, 20,  0]
        elif self.wave < 6:
            weights = [50, 30, 20]
        else:
            weights = [25, 40, 35]
        return random.choices(["infantry", "runner", "tank"], weights=weights)[0]

    def _configure(self):
        w = self.wave
        if self.etype == "infantry":
            self.image       = _load_image("enemy.png", RED, (40, 40))
            self.max_hp      = 30 + w * 5
            self.speed       = 0.7 + w * 0.1
            self.score       = 10
            self.dmg_to_base = 10
            self.color       = RED
        elif self.etype == "runner":
            self.image       = _load_image("enemy.png", ORANGE, (30, 36))
            self.max_hp      = 15 + w * 3
            self.speed       = 2.0 + w * 0.15
            self.score       = 15
            self.dmg_to_base = 5
            self.color       = ORANGE
        else:  # tank
            self.image       = _load_image("enemy.png", DARK_RED, (56, 56))
            self.max_hp      = 80 + w * 15
            self.speed       = 0.35
            self.score       = 30
            self.dmg_to_base = 20
            self.color       = DARK_RED
        self.hp   = self.max_hp
        self.rect = self.image.get_rect()

    def take_hit(self, dmg):
        self.hp   -= dmg
        self.flash = 8

    def update(self, units=None):
        if units:
            best, bd = None, 260
            for u in units:
                if u.alive:
                    d = math.hypot(
                        u.rect.centerx - self.rect.centerx,
                        u.rect.centery - self.rect.centery
                    )
                    if d < bd:
                        best, bd = u, d
            if best:
                dx   = best.rect.centerx - self.rect.centerx
                dy   = best.rect.centery - self.rect.centery
                dist = math.hypot(dx, dy) or 1
                self.rect.x += dx / dist * self.speed
                self.rect.y += dy / dist * self.speed
                if self.flash:
                    self.flash -= 1
                return
        self.rect.y += self.speed
        if self.flash:
            self.flash -= 1

    def draw(self, surf):
        img = self.image
        if self.flash and self.flash % 2 == 0:
            img = self.image.copy()
            img.fill((255, 255, 255, 160), special_flags=pygame.BLEND_RGBA_ADD)
        surf.blit(img, self.rect)
        # mini health bar
        r  = self.hp / self.max_hp
        bw = self.rect.width
        bx, by = self.rect.x, self.rect.y - 8
        pygame.draw.rect(surf, DARK_RED, (bx, by, bw, 5))
        bar_color = HEALTH_G if r > .5 else (HEALTH_Y if r > .25 else HEALTH_R)
        pygame.draw.rect(surf, bar_color, (bx, by, int(bw * r), 5))
