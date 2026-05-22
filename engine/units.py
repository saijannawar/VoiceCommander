"""
engine/units.py — Unit sprite class with all abilities
"""
import pygame
import math
import os
from constants import (
    WHITE, DARK, GOLD, GRAY, CYAN, HEALTH_G, HEALTH_Y, HEALTH_R,
    YELLOW, RED, ORANGE, ASSETS_DIR
)
from engine.bullets import Bullet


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


class Unit(pygame.sprite.Sprite):
    RESPAWN_FRAMES = 300   # 5 seconds at 60 FPS

    JUMP_CD   = 90
    SHIELD_CD = 240
    CHARGE_CD = 180
    SNIPE_CD  = 120

    def __init__(self, name, color, x, y, bullets, particles, shake):
        super().__init__()
        self.name      = name
        self.color     = color
        self.home      = (x, y)
        self.base_img  = _load_image(f"{name}.png", color)
        self.image     = self.base_img.copy()
        self.rect      = self.image.get_rect(center=(x, y))
        self.bullets   = bullets
        self.particles = particles
        self.shake     = shake

        self.speed    = 3
        self.selected = False
        self.alive    = True
        self.hp       = 100
        self.max_hp   = 100
        self.resp_t   = 0

        # movement
        self.dest    = None
        self.holding = False

        # states
        self.shielded  = False
        self.shield_t  = 0
        self.jumping   = False
        self.jump_t    = 0
        self.jump_off  = 0
        self.charging  = False
        self.charge_spd = 0

        # cooldowns
        self.cd_jump   = 0
        self.cd_shield = 0
        self.cd_charge = 0
        self.cd_snipe  = 0
        self.auto_cd   = 0
        self.auto_range = 220
        self.auto_rate  = 35

        # status display
        self.status   = "IDLE"
        self.status_t = 0
        self.hit_flash = 0

    # ── Orders ───────────────────────────────────────────────
    def order(self, action, target):
        if not self.alive:
            return
        self.status   = action
        self.status_t = 100

        if action == "MOVE":
            if isinstance(target, tuple):
                self.dest = target
                self.holding = False
                self.charging = False

        elif action == "ATTACK":
            loc = target if target else "UP"
            self.bullets.add(Bullet(self.rect.centerx, self.rect.centery, loc))
            self.particles.muzzle_flash(self.rect.centerx, self.rect.centery)

        elif action == "JUMP":
            if self.cd_jump <= 0:
                self.jumping = True
                self.jump_t  = 45
                self.cd_jump = self.JUMP_CD
                self.particles.jump_dust(self.rect.centerx, self.rect.bottom)

        elif action == "SHIELD":
            if self.cd_shield <= 0:
                self.shielded = True
                self.shield_t = 200
                self.cd_shield = self.SHIELD_CD
                self.particles.shield_burst(self.rect.centerx, self.rect.centery)

        elif action == "RETREAT":
            self.dest     = self.home
            self.holding  = False
            self.charging = False

        elif action == "HEAL":
            if self.name == "robot":
                self.hp = min(self.max_hp, self.hp + 45)
                self.particles.heal_sparkle(self.rect.centerx, self.rect.centery)

        elif action == "SNIPE":
            if self.name == "sniper" and self.cd_snipe <= 0:
                loc = target if target else "UP"
                self.bullets.add(
                    Bullet(self.rect.centerx, self.rect.centery, loc, snipe=True)
                )
                self.particles.muzzle_flash(self.rect.centerx, self.rect.centery)
                self.cd_snipe = self.SNIPE_CD

        elif action == "CHARGE":
            if self.name == "soldier" and self.cd_charge <= 0:
                self.charging   = True
                self.charge_spd = 6
                self.cd_charge  = self.CHARGE_CD
                if isinstance(target, tuple):
                    self.dest = target
                else:
                    self.dest = (self.rect.x, self.rect.y - 220)

        elif action == "HOLD":
            self.holding  = True
            self.dest     = None
            self.charging = False

        elif action == "REGROUP":
            self.dest     = self.home
            self.holding  = False
            self.charging = False

        elif action == "STOP":
            self.dest     = None
            self.holding  = False
            self.charging = False

        elif action == "TAUNT":
            self.particles.explode(
                self.rect.centerx, self.rect.centery, self.color, 12
            )

    # ── Damage ───────────────────────────────────────────────
    def hit(self, dmg):
        if not self.alive:
            return
        if self.shielded:
            dmg = max(0, dmg - 18)
        if self.jumping:
            dmg = int(dmg * 0.25)
        self.hp -= dmg
        self.hit_flash = 10
        if self.hp <= 0:
            self._die()

    def _die(self):
        self.alive  = False
        self.hp     = 0
        self.dest   = None
        self.particles.explode(self.rect.centerx, self.rect.centery, self.color, 18)
        self.shake.trigger(6, 12)
        self.image.set_alpha(0)
        self.resp_t = self.RESPAWN_FRAMES

    def _respawn(self):
        self.alive    = True
        self.hp       = self.max_hp
        self.rect.center = self.home
        self.image    = self.base_img.copy()
        self.image.set_alpha(255)
        self.shielded = False
        self.jumping  = False
        self.charging = False
        self.holding  = False
        self.dest     = None
        self.status   = "RESPAWNED"
        self.status_t = 80

    # ── Auto-attack when holding ─────────────────────────────
    def _try_auto(self, enemies):
        if not self.holding or self.auto_cd > 0:
            return
        best, bd = None, self.auto_range
        for e in enemies:
            d = math.hypot(
                e.rect.centerx - self.rect.centerx,
                e.rect.centery - self.rect.centery
            )
            if d < bd:
                best, bd = e, d
        if best:
            tgt = (best.rect.centerx, best.rect.centery)
            is_snipe = (self.name == "sniper")
            self.bullets.add(
                Bullet(self.rect.centerx, self.rect.centery, tgt, snipe=is_snipe)
            )
            self.particles.muzzle_flash(self.rect.centerx, self.rect.centery)
            self.auto_cd = self.auto_rate

    # ── Update ───────────────────────────────────────────────
    def update(self, enemies=None):
        for attr in ("cd_jump", "cd_shield", "cd_charge", "cd_snipe",
                     "auto_cd", "status_t", "hit_flash"):
            v = getattr(self, attr)
            if v > 0:
                setattr(self, attr, v - 1)

        if not self.alive:
            self.resp_t -= 1
            if self.resp_t <= 0:
                self._respawn()
            return

        # movement
        spd = self.speed + (self.charge_spd if self.charging else 0)
        if self.dest:
            dx   = self.dest[0] - self.rect.centerx
            dy   = self.dest[1] - self.rect.centery
            dist = math.hypot(dx, dy)
            if dist > 5:
                self.rect.centerx += dx / dist * spd
                self.rect.centery += dy / dist * spd
                if self.charging:
                    self.particles.charge_trail(
                        self.rect.centerx, self.rect.centery, self.color
                    )
            else:
                self.dest       = None
                self.charging   = False
                self.charge_spd = 0

        # jump arc
        if self.jumping:
            self.jump_t -= 1
            self.jump_off = int(math.sin((self.jump_t / 45) * math.pi) * 35)
            if self.jump_t <= 0:
                self.jumping  = False
                self.jump_off = 0

        # shield decay
        if self.shielded:
            self.shield_t -= 1
            if self.shield_t <= 0:
                self.shielded = False
            import random
            if random.random() < 0.25:
                self.particles.shield_burst(
                    self.rect.centerx, self.rect.centery - self.jump_off
                )

        if enemies:
            self._try_auto(enemies)

    # ── Draw ─────────────────────────────────────────────────
    def draw(self, surf, font_sm):
        if not self.alive:
            return
        dy = self.rect.y - self.jump_off

        img = self.image
        if self.hit_flash and self.hit_flash % 3 == 0:
            img = self.image.copy()
            img.fill((255, 80, 80, 120), special_flags=pygame.BLEND_RGBA_ADD)
        surf.blit(img, (self.rect.x, dy))

        if self.shielded:
            pygame.draw.circle(
                surf, CYAN,
                (self.rect.centerx, dy + self.rect.h // 2),
                self.rect.w // 2 + 10, 3
            )

        if self.selected:
            pygame.draw.rect(
                surf, WHITE,
                pygame.Rect(self.rect.x - 5, dy - 5,
                            self.rect.w + 10, self.rect.h + 10), 2
            )

        # health bar
        bw = self.rect.w + 10
        bx = self.rect.x - 5
        by = dy - 13
        r  = self.hp / self.max_hp
        bc = HEALTH_G if r > .5 else (HEALTH_Y if r > .25 else HEALTH_R)
        pygame.draw.rect(surf, DARK,      (bx, by, bw, 6))
        pygame.draw.rect(surf, bc,        (bx, by, int(bw * r), 6))
        pygame.draw.rect(surf, WHITE,     (bx, by, bw, 6), 1)

        # status popup
        if self.status_t > 0:
            alpha = min(255, self.status_t * 4)
            t = font_sm.render(self.status, True, GOLD)
            t.set_alpha(alpha)
            surf.blit(t, (self.rect.centerx - t.get_width() // 2, dy - 28))
