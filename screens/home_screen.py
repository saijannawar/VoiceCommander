"""
screens/home_screen.py — Home / Main menu screen
"""
import pygame
import random
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    WHITE, GRAY, LIGHT_GRAY,
    ACCENT, GOLD, CYAN, RED, GREEN, ORANGE, YELLOW, PURPLE
)
from database import get_user_best

# Return codes
HOME_PLAY        = "PLAY"
HOME_LEADERBOARD = "LEADERBOARD"
HOME_QUIT        = "QUIT"

# ── Layout constants ──────────────────────────────────────────
PANEL_W   = 268
PANEL_H   = 200
PANEL_GAP = 12    # gap between panels
BTN_W     = 250
BTN_H     = 52
BTN_GAP   = 14


class HomeScreen:
    """
    Home/Menu screen shown after login.
    Returns one of: HOME_PLAY, HOME_LEADERBOARD, HOME_QUIT, or None (window closed)
    """

    def __init__(self, screen, clock, current_user):
        self.screen       = screen
        self.clock        = clock
        self.current_user = current_user
        self.font_lg  = pygame.font.Font(None, 82)
        self.font     = pygame.font.Font(None, 36)
        self.font_sm  = pygame.font.Font(None, 24)

        sw, sh = SCREEN_WIDTH, SCREEN_HEIGHT
        cx = sw // 2

        # 3 stacked centred buttons, positioned in lower quarter
        btn_block_top = sh - 240
        self.btn_play  = pygame.Rect(cx - BTN_W // 2, btn_block_top,                   BTN_W, BTN_H)
        self.btn_board = pygame.Rect(cx - BTN_W // 2, btn_block_top + BTN_H + BTN_GAP, BTN_W, BTN_H)
        self.btn_quit  = pygame.Rect(cx - BTN_W // 2, btn_block_top + (BTN_H + BTN_GAP) * 2, BTN_W, BTN_H)

        self.stars = self._make_stars()
        self.tick  = 0

        if current_user and not current_user.get("guest"):
            self.best = get_user_best(current_user["id"])
        else:
            self.best = None

    def _make_stars(self):
        return [
            (random.randint(0, SCREEN_WIDTH),
             random.randint(0, SCREEN_HEIGHT),
             random.choice([1, 1, 1, 2]))
            for _ in range(160)
        ]

    def _draw_btn(self, rect, label, color, hover_color):
        mouse = pygame.mouse.get_pos()
        c = hover_color if rect.collidepoint(mouse) else color
        s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        s.fill((*c, 225))
        self.screen.blit(s, (rect.x, rect.y))
        pygame.draw.rect(self.screen, WHITE, rect, 2, border_radius=10)
        t = self.font.render(label, True, WHITE)
        self.screen.blit(t, (rect.centerx - t.get_width() // 2,
                              rect.centery - t.get_height() // 2))

    def _draw_command_panel(self, x, y, header, items, color):
        # Panel background
        s = pygame.Surface((PANEL_W, PANEL_H), pygame.SRCALPHA)
        s.fill((14, 14, 34, 210))
        self.screen.blit(s, (x, y))
        pygame.draw.rect(self.screen, color,
                         (x, y, PANEL_W, PANEL_H), 1, border_radius=8)

        # Header
        h_t = self.font_sm.render(header, True, color)
        self.screen.blit(h_t, (x + 10, y + 10))

        # Divider under header
        pygame.draw.line(self.screen, (40, 40, 70),
                         (x + 8, y + 32), (x + PANEL_W - 8, y + 32), 1)

        # Items — evenly spaced
        item_area_h = PANEL_H - 42      # available height below divider
        row_h       = item_area_h // max(len(items), 1)
        for i, item in enumerate(items):
            i_t = self.font_sm.render(item, True, LIGHT_GRAY)
            iy  = y + 38 + i * row_h + (row_h - i_t.get_height()) // 2
            self.screen.blit(i_t, (x + 12, iy))

    def run(self):
        while True:
            self.tick += 1
            self.clock.tick(60)
            sw, sh = SCREEN_WIDTH, SCREEN_HEIGHT
            cx     = sw // 2

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.btn_play.collidepoint(event.pos):
                        return HOME_PLAY
                    elif self.btn_board.collidepoint(event.pos):
                        return HOME_LEADERBOARD
                    elif self.btn_quit.collidepoint(event.pos):
                        return HOME_QUIT
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        return HOME_PLAY
                    elif event.key == pygame.K_ESCAPE:
                        return HOME_QUIT

            # ── Background ─────────────────────────────────────
            self.screen.fill((6, 6, 14))
            pulse = 55 + int(18 * abs(pygame.math.Vector2(1, 0).rotate(self.tick * 0.3).x))
            for sx, sy, r in self.stars:
                pygame.draw.circle(self.screen, (pulse, pulse, pulse + 28), (sx, sy), r)

            # ── Title ──────────────────────────────────────────
            title = self.font_lg.render("VOICE COMMANDER", True, GOLD)
            self.screen.blit(title, (cx - title.get_width() // 2, 38))

            sub = self.font_sm.render("Final Battle  ·  v2.0", True, CYAN)
            self.screen.blit(sub, (cx - sub.get_width() // 2, 120))

            pygame.draw.line(self.screen, ACCENT,
                             (cx - 330, 146), (cx + 330, 146), 2)

            # ── Welcome / Guest notice ─────────────────────────
            if self.current_user and not self.current_user.get("guest"):
                wlc = self.font.render(
                    f"Welcome, {self.current_user['username']}!", True, GREEN
                )
                self.screen.blit(wlc, (cx - wlc.get_width() // 2, 158))
                if self.best is not None:
                    bs = self.font_sm.render(f"Personal Best: {self.best}", True, GOLD)
                    self.screen.blit(bs, (cx - bs.get_width() // 2, 193))
            else:
                gt = self.font_sm.render(
                    "Playing as Guest — your scores won't be saved", True, ORANGE
                )
                self.screen.blit(gt, (cx - gt.get_width() // 2, 163))

            # ── Command cheat-sheet panels ─────────────────────
            panels = [
                ("🎙 UNITS",    CYAN,   ["soldier / sniper / robot",
                                          "all / everyone",
                                          "alpha  (soldier + sniper)",
                                          "bravo  (robot)"]),
                ("⚔  COMBAT",  RED,    ["attack / fire / shoot",
                                          "snipe  (sniper only)",
                                          "charge  (soldier rush)",
                                          "airstrike  [cooldown]"]),
                ("🧠 TACTICAL", YELLOW, ["move / advance + location",
                                          "hold  (auto-attack mode)",
                                          "shield  (reduce damage)",
                                          "jump  (evade bullets)"]),
                ("🔁 SUPPORT",  GREEN,  ["retreat / regroup to base",
                                          "heal  (robot heals team)",
                                          "stop / halt",
                                          "taunt  (burst effect)"]),
            ]

            n         = len(panels)
            total_w   = n * PANEL_W + (n - 1) * PANEL_GAP
            start_x   = cx - total_w // 2
            panel_y   = 215

            for i, (hdr, color, items) in enumerate(panels):
                px = start_x + i * (PANEL_W + PANEL_GAP)
                self._draw_command_panel(px, panel_y, hdr, items, color)

            # ── Divider above buttons ───────────────────────────
            pygame.draw.line(self.screen, ACCENT,
                             (cx - 330, self.btn_play.top - 18),
                             (cx + 330, self.btn_play.top - 18), 1)

            # ── Buttons ────────────────────────────────────────
            self._draw_btn(self.btn_play,  "▶  PLAY",          (28, 115, 48),  (45, 165, 75))
            self._draw_btn(self.btn_board, "🏆  LEADERBOARD",   (95, 75, 18),   (140, 110, 28))
            self._draw_btn(self.btn_quit,  "✕  QUIT",           (115, 28, 28),  (170, 45, 45))

            # ── Bottom hint ────────────────────────────────────
            hint = self.font_sm.render("SPACE — Play  ·  ESC — Quit", True, GRAY)
            self.screen.blit(hint, (cx - hint.get_width() // 2, sh - 22))

            pygame.display.flip()
