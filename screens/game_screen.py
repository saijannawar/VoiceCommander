"""
screens/game_screen.py — Full gameplay screen
"""
import pygame
import random
import math
import os
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, LOCATIONS, ASSETS_DIR,
    BLACK, DARK, WHITE, GRAY, LIGHT_GRAY,
    ACCENT, GOLD, CYAN, RED, GREEN, ORANGE, YELLOW, PURPLE
)
from engine.particles import ParticleSystem, ScreenShake
from engine.bullets   import Bullet, Missile
from engine.enemies   import Enemy
from engine.units     import Unit
from engine.hud       import draw_hud
from engine.voice     import CMD_QUEUE, LOG_QUEUE, speak, NLPEngine


def _load_bg():
    path = os.path.join(ASSETS_DIR, "map.png")
    try:
        img = pygame.image.load(path)
        img = img.convert()
        return pygame.transform.scale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
    except Exception:
        surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        surf.fill(BLACK)
        return surf


def _draw_background(surf, bg_img, font_sm):
    surf.blit(bg_img, (0, 0))
    zone_names = ["ridge", "base", "flank", "center", "outpost"]
    for name in zone_names:
        pos = LOCATIONS[name]
        pygame.draw.circle(surf, (50, 50, 90),  pos, 30, 1)
        pygame.draw.circle(surf, (30, 30, 60),  pos, 50, 1)
        zt = font_sm.render(name.upper(), True, (70, 70, 110))
        surf.blit(zt, (pos[0] - zt.get_width() // 2, pos[1] - 8))
    pygame.draw.line(surf, (60, 55, 25),
                     (0, SCREEN_HEIGHT - 115), (SCREEN_WIDTH, SCREEN_HEIGHT - 115), 2)
    bt = font_sm.render("— BASE PERIMETER —", True, (80, 75, 30))
    surf.blit(bt, (SCREEN_WIDTH // 2 - bt.get_width() // 2, SCREEN_HEIGHT - 112))


def _new_game(bg_img=None):
    particles = ParticleSystem()
    shake     = ScreenShake()
    bullets   = pygame.sprite.Group()
    enemies   = pygame.sprite.Group()
    missiles  = pygame.sprite.Group()

    soldier = Unit("soldier", GREEN,  480, 560, bullets, particles, shake)
    sniper  = Unit("sniper",  PURPLE, 380, 560, bullets, particles, shake)
    robot   = Unit("robot",   CYAN,   580, 560, bullets, particles, shake)
    units   = pygame.sprite.Group(soldier, sniper, robot)
    umap    = {"soldier": soldier, "sniper": sniper, "robot": robot}

    return dict(
        particles=particles, shake=shake,
        bullets=bullets, enemies=enemies, missiles=missiles,
        units=units, umap=umap,
        score=0, base_hp=100, wave=1,
        spawn_t=0, wave_t=0,
        airstrike_cd=0,
        log="Listening...",
        wave_flash=0,
        typing=False, typed_in="",
    )


class GameScreen:
    """
    Full gameplay screen.
    Returns: ("GAMEOVER", score, wave)
    """

    def __init__(self, screen, clock):
        self.screen  = screen
        self.clock   = clock
        self.font_lg = pygame.font.Font(None, 72)
        self.font    = pygame.font.Font(None, 36)
        self.font_sm = pygame.font.Font(None, 24)
        self.bg_img  = _load_bg()

    def _draw_pause(self):
        sw, sh = SCREEN_WIDTH, SCREEN_HEIGHT
        ov = pygame.Surface((sw, sh), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 160))
        self.screen.blit(ov, (0, 0))
        t1 = self.font_lg.render("PAUSED", True, WHITE)
        t2 = self.font.render("P — Resume  |  ESC — Exit to Home", True, GRAY)
        self.screen.blit(t1, (sw // 2 - t1.get_width() // 2, sh // 2 - 60))
        self.screen.blit(t2, (sw // 2 - t2.get_width() // 2, sh // 2 + 20))

    def run(self):
        STATE_PLAYING = "playing"
        STATE_PAUSED  = "paused"

        state = STATE_PLAYING
        g     = _new_game()
        speak("Defend the Base!")

        running = True
        while running:
            self.clock.tick(FPS)

            # ── Events ────────────────────────────────────────
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return ("GAMEOVER", g["score"], g["wave"])

                elif event.type == pygame.KEYDOWN:
                    if state == STATE_PLAYING:
                        if g["typing"]:
                            if event.key == pygame.K_RETURN:
                                txt = g["typed_in"].strip()
                                if txt:
                                    cmd = NLPEngine.process(txt)
                                    if cmd["action"] and cmd["units"]:
                                        CMD_QUEUE.put(cmd)
                                        LOG_QUEUE.put(f"⌨ {txt}")
                                g["typed_in"] = ""
                                g["typing"]   = False
                            elif event.key == pygame.K_BACKSPACE:
                                g["typed_in"] = g["typed_in"][:-1]
                            elif event.key == pygame.K_ESCAPE:
                                g["typing"]   = False
                                g["typed_in"] = ""
                            else:
                                g["typed_in"] += event.unicode
                        else:
                            if event.key == pygame.K_p:
                                state = STATE_PAUSED
                            elif event.key == pygame.K_t:
                                g["typing"] = True
                            elif event.key == pygame.K_ESCAPE:
                                return ("GAMEOVER", g["score"], g["wave"])
                    elif state == STATE_PAUSED:
                        if event.key == pygame.K_p:
                            state = STATE_PLAYING
                        elif event.key == pygame.K_ESCAPE:
                            return ("GAMEOVER", g["score"], g["wave"])

            # ── Game Logic ────────────────────────────────────
            if state == STATE_PLAYING:
                # Voice / typed commands
                while not CMD_QUEUE.empty():
                    cmd = CMD_QUEUE.get()
                    for u in g["units"]:
                        u.selected = False

                    action      = cmd["action"]
                    target      = cmd["target_loc"]
                    units_named = cmd["units"]

                    if action == "AIRSTRIKE":
                        if g["airstrike_cd"] <= 0:
                            tx, ty = (target if isinstance(target, tuple)
                                      else (SCREEN_WIDTH // 2, 250))
                            g["missiles"].add(
                                Missile(tx, ty, g["particles"], g["shake"])
                            )
                            g["airstrike_cd"] = 600
                            speak("Airstrike incoming!")
                        else:
                            speak("Airstrike not ready!")

                    elif action == "HEAL":
                        r = g["umap"].get("robot")
                        if r and r.alive:
                            r.selected = True
                            for u in g["units"]:
                                if u.alive:
                                    u.hp = min(u.max_hp, u.hp + 35)
                                    g["particles"].heal_sparkle(
                                        u.rect.centerx, u.rect.centery
                                    )
                            speak("Robot healing team!")
                        else:
                            speak("Robot unavailable!")

                    elif action == "REGROUP":
                        for u in g["units"]:
                            u.selected = True
                            u.order("REGROUP", None)
                        speak("Regrouping to base!")

                    else:
                        for name in units_named:
                            u = g["umap"].get(name)
                            if u:
                                u.selected = True
                                u.order(action, target)
                        speak(random.choice([
                            "Roger!", "On it!", "Moving out!",
                            "Acknowledged!", "Copy that!"
                        ]))

                while not LOG_QUEUE.empty():
                    g["log"] = LOG_QUEUE.get()

                # Wave timing
                g["wave_t"]  += 1
                g["spawn_t"] += 1
                spawn_interval = max(35, 110 - g["wave"] * 8)
                max_on_screen  = 6  + g["wave"] * 3

                if (g["spawn_t"] > spawn_interval and
                        len(g["enemies"]) < max_on_screen):
                    g["enemies"].add(Enemy(wave=g["wave"]))
                    g["spawn_t"] = 0

                if g["wave_t"] > 1800:
                    g["wave"]      += 1
                    g["wave_t"]     = 0
                    g["wave_flash"] = 60
                    speak(f"Wave {g['wave']}!")

                # Airstrike cooldown
                if g["airstrike_cd"] > 0:
                    g["airstrike_cd"] -= 1
                    if g["airstrike_cd"] == 0:
                        speak("Airstrike ready!")

                # Missile hit check
                for mis in list(g["missiles"]):
                    mis.update()
                    if mis.done:
                        for e in list(g["enemies"]):
                            d = math.hypot(
                                e.rect.centerx - mis.tx,
                                e.rect.centery - mis.ty
                            )
                            if d < Missile.BLAST_RADIUS:
                                e.take_hit(999)

                # Updates
                unit_list  = list(g["units"])
                enemy_list = list(g["enemies"])
                for u in unit_list:  u.update(enemy_list)
                for e in enemy_list: e.update(unit_list)
                g["bullets"].update()
                g["particles"].update()

                # Bullet ↔ enemy collisions — ONE SHOT KILL
                for b in list(g["bullets"]):
                    for e in list(g["enemies"]):
                        if b.rect.colliderect(e.rect):
                            # Instant kill regardless of HP
                            b.kill()
                            g["particles"].explode(
                                e.rect.centerx, e.rect.centery, e.color
                            )
                            g["score"] += e.score
                            g["shake"].trigger(3, 6)
                            e.kill()
                            break

                # Enemy ↔ unit collisions
                for e in list(g["enemies"]):
                    for u in unit_list:
                        if u.alive and e.rect.colliderect(u.rect):
                            u.hit(8)
                            g["particles"].explode(
                                e.rect.centerx, e.rect.centery, ORANGE, 10
                            )
                            e.kill()
                            break

                # Enemy reaches base
                for e in list(g["enemies"]):
                    if e.rect.y > SCREEN_HEIGHT - 118:
                        g["base_hp"] -= e.dmg_to_base
                        g["shake"].trigger(10, 18)
                        e.kill()
                        speak("Base hit!")

                # Check game over
                if g["base_hp"] <= 0:
                    g["base_hp"] = 0
                    return ("GAMEOVER", g["score"], g["wave"])

                # ── Draw ──────────────────────────────────────
                offset     = g["shake"].get_offset()
                game_surf  = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
                _draw_background(game_surf, self.bg_img, self.font_sm)
                g["particles"].draw(game_surf)
                for e in enemy_list: e.draw(game_surf)
                g["bullets"].draw(game_surf)
                g["missiles"].draw(game_surf)
                for u in unit_list: u.draw(game_surf, self.font_sm)
                self.screen.blit(game_surf, offset)
                draw_hud(self.screen, self.font, self.font_sm, g)

            elif state == STATE_PAUSED:
                # Redraw last frame + pause overlay
                offset    = (0, 0)
                game_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
                _draw_background(game_surf, self.bg_img, self.font_sm)
                g["particles"].draw(game_surf)
                unit_list  = list(g["units"])
                enemy_list = list(g["enemies"])
                for e in enemy_list: e.draw(game_surf)
                g["bullets"].draw(game_surf)
                for u in unit_list: u.draw(game_surf, self.font_sm)
                self.screen.blit(game_surf, offset)
                draw_hud(self.screen, self.font, self.font_sm, g)
                self._draw_pause()

            pygame.display.flip()

        return ("GAMEOVER", g["score"], g["wave"])
