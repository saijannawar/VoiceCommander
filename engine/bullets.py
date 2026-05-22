"""
engine/bullets.py — Bullet and Missile sprite classes
"""
import pygame
import math
from constants import CYAN, YELLOW, ORANGE, SCREEN_WIDTH, SCREEN_HEIGHT


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, target, damage=12, snipe=False):
        super().__init__()
        w, h = (22, 4) if snipe else (11, 4)
        self.image  = pygame.Surface((w, h), pygame.SRCALPHA)
        self.image.fill(CYAN if snipe else YELLOW)
        self.rect   = self.image.get_rect(center=(x, y))
        self.damage = 55 if snipe else damage
        speed = 24 if snipe else 18

        if isinstance(target, tuple):
            dx, dy = target[0] - x, target[1] - y
            ang = math.atan2(dy, dx)
            self.vx = math.cos(ang) * speed
            self.vy = math.sin(ang) * speed
        elif target == "UP":
            self.vx, self.vy = 0, -speed
        elif target == "DOWN":
            self.vx, self.vy = 0,  speed
        else:
            self.vx, self.vy = 0, -speed

    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        sr = pygame.display.get_surface().get_rect()
        if not sr.colliderect(self.rect):
            self.kill()


class Missile(pygame.sprite.Sprite):
    BLAST_RADIUS = 120

    def __init__(self, tx, ty, particles, shake):
        super().__init__()
        self.tx        = tx
        self.ty        = ty
        self.particles = particles
        self.shake     = shake
        self.image     = pygame.Surface((14, 36), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, ORANGE, [(7, 0), (0, 36), (14, 36)])
        self.rect  = self.image.get_rect(centerx=tx, bottom=0)
        self.speed = 16
        self.done  = False

    def update(self):
        if self.done:
            return
        self.rect.y += self.speed
        if self.rect.centery >= self.ty:
            self.particles.airstrike_explosion(self.rect.centerx, self.ty)
            self.shake.trigger(14, 25)
            self.done = True
            self.kill()
