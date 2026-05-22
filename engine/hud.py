"""
engine/hud.py — HUD drawing helpers for the game screen
"""
import pygame
import math
from constants import (
    DARK, ACCENT, GOLD, CYAN, WHITE, GRAY, LIGHT_GRAY,
    YELLOW, ORANGE, RED, GREEN, PURPLE, PINK,
    HEALTH_G, HEALTH_Y, HEALTH_R, SCREEN_HEIGHT
)


def _panel(surf, x, y, w, h, bg=(20, 20, 45, 200), border=None, bw=2):
    if border is None:
        border = ACCENT
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    s.fill(bg)
    surf.blit(s, (x, y))
    pygame.draw.rect(surf, border, (x, y, w, h), bw)


def draw_health_bar(surf, x, y, w, h, ratio, border=True):
    c = HEALTH_G if ratio > .5 else (HEALTH_Y if ratio > .25 else HEALTH_R)
    pygame.draw.rect(surf, DARK, (x, y, w, h))
    pygame.draw.rect(surf, c,    (x, y, int(w * ratio), h))
    if border:
        pygame.draw.rect(surf, LIGHT_GRAY, (x, y, w, h), 1)


def draw_hud(screen, font, font_sm, g):
    sw, sh = screen.get_size()
    unit_list = list(g["units"])

    # ── top bar ────────────────────────────────────────────
    _panel(screen, 0, 0, sw, 58, bg=(10, 10, 22, 215), border=ACCENT)

    score_t = font.render(f"⚡ {g['score']}", True, GOLD)
    screen.blit(score_t, (22, 12))

    wave_t = font.render(f"WAVE  {g['wave']}", True, CYAN)
    screen.blit(wave_t, (sw // 2 - wave_t.get_width() // 2, 12))

    base_lbl = font_sm.render("BASE HP", True, LIGHT_GRAY)
    screen.blit(base_lbl, (sw - 310, 10))
    draw_health_bar(screen, sw - 235, 10, 210, 22, g["base_hp"] / 100)
    hp_n = font_sm.render(f"{g['base_hp']}%", True, WHITE)
    screen.blit(hp_n, (sw - 235 + 85, 14))

    # ── bottom panel ───────────────────────────────────────
    py = sh - 112
    _panel(screen, 0, py, sw, 112, bg=(8, 8, 20, 215), border=ACCENT)

    UNIT_C = {"soldier": GREEN, "sniper": PURPLE, "robot": CYAN}
    UNIT_L = {"soldier": "SOLDIER", "sniper": "SNIPER", "robot": "ROBOT"}

    for i, u in enumerate(unit_list):
        px  = 20 + i * 295
        uc  = UNIT_C.get(u.name, WHITE)
        bg  = (30, 60, 30, 180) if u.selected else (15, 15, 35, 180)
        _panel(screen, px, py + 8, 280, 96,
               bg=bg, border=uc if u.selected else GRAY)

        lbl = font.render(UNIT_L.get(u.name, u.name.upper()), True, uc)
        screen.blit(lbl, (px + 10, py + 12))

        if u.alive:
            draw_health_bar(screen, px + 10, py + 46, 200, 11, u.hp / u.max_hp)
            hp_t = font_sm.render(f"{u.hp}/{u.max_hp}", True, WHITE)
            screen.blit(hp_t, (px + 10, py + 62))
            st_t = font_sm.render(
                u.status, True, YELLOW if u.status != "IDLE" else GRAY
            )
            screen.blit(st_t, (px + 140, py + 62))

            icons = (
                ("🛡" if u.shielded else "") +
                ("↑"  if u.jumping  else "") +
                ("⚔"  if u.holding  else "") +
                ("⚡"  if u.charging else "")
            )
            if icons:
                ic_t = font.render(icons, True, WHITE)
                screen.blit(ic_t, (px + 220, py + 10))

            dot_x = px + 10
            for cd_name, max_cd, dot_c in [
                ("cd_jump",   u.JUMP_CD,   YELLOW),
                ("cd_shield", u.SHIELD_CD, CYAN),
                ("cd_charge", u.CHARGE_CD, ORANGE),
                ("cd_snipe",  u.SNIPE_CD,  PINK),
            ]:
                cd    = getattr(u, cd_name)
                ready = cd <= 0
                pygame.draw.circle(
                    screen, dot_c if ready else GRAY, (dot_x, py + 90), 5
                )
                dot_x += 18
        else:
            dead_t = font.render("💀  KIA", True, RED)
            screen.blit(dead_t, (px + 10, py + 38))
            rt   = math.ceil(u.resp_t / 60)
            rt_t = font_sm.render(f"Respawn {rt}s", True, ORANGE)
            screen.blit(rt_t, (px + 10, py + 68))

    # ── log + airstrike ────────────────────────────────────
    lx = 20 + 3 * 295 + 10
    screen.blit(font_sm.render("LAST CMD:", True, ACCENT), (lx, py + 10))
    screen.blit(font_sm.render(g["log"][:52], True, WHITE),  (lx, py + 30))
    air_ready = g["airstrike_cd"] <= 0
    air_c     = GOLD if air_ready else GRAY
    air_lbl   = ("🚀 AIRSTRIKE READY" if air_ready
                 else f"🚀 AIRSTRIKE {math.ceil(g['airstrike_cd'] / 60)}s")
    screen.blit(font_sm.render(air_lbl, True, air_c), (lx, py + 52))

    # typing overlay
    if g.get("typing"):
        ts  = pygame.Surface((700, 52), pygame.SRCALPHA)
        ts.fill((15, 15, 50, 230))
        tx  = sw // 2 - 350
        tly = sh // 2 - 26
        screen.blit(ts, (tx, tly))
        pygame.draw.rect(screen, ACCENT, (tx, tly, 700, 52), 2)
        t_txt = font.render(f"CMD ▶  {g['typed_in']}_", True, CYAN)
        screen.blit(t_txt, (tx + 14, tly + 10))

    # wave warning flash
    if g.get("wave_flash", 0) > 0:
        alpha = min(255, g["wave_flash"] * 6)
        ws = pygame.Surface((sw, sh), pygame.SRCALPHA)
        ws.fill((255, 100, 0, min(alpha, 60)))
        screen.blit(ws, (0, 0))
        wt = font.render(f"⚠  WAVE {g['wave']} INCOMING!", True, ORANGE)
        wt.set_alpha(alpha)
        screen.blit(wt, (sw // 2 - wt.get_width() // 2, sh // 2 - 30))
        g["wave_flash"] -= 1
