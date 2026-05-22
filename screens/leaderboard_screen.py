"""
screens/leaderboard_screen.py — Top 10 global scores display
"""
import pygame
import random
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    WHITE, GRAY, LIGHT_GRAY,
    ACCENT, GOLD, CYAN, RED, GREEN
)
from database import get_top10_scores

# ── Table layout (all relative to TABLE_X origin) ────────────
TABLE_W  = 860
TABLE_X  = (SCREEN_WIDTH - TABLE_W) // 2   # left edge of table

# Column X offsets from TABLE_X, and widths
COLS = [
    ("RANK",   0,    60),
    ("PLAYER", 70,   230),
    ("SCORE",  310,  120),
    ("WAVE",   440,  80),
    ("DATE",   530,  220),
]


class LeaderboardScreen:
    """
    Displays the global top-10 scores.
    Current user's entries are highlighted in gold.
    """

    def __init__(self, screen, clock, current_user):
        self.screen       = screen
        self.clock        = clock
        self.current_user = current_user
        self.font_lg  = pygame.font.Font(None, 62)
        self.font     = pygame.font.Font(None, 32)
        self.font_sm  = pygame.font.Font(None, 24)
        self.font_xs  = pygame.font.Font(None, 22)

        sw, sh = SCREEN_WIDTH, SCREEN_HEIGHT
        self.btn_back = pygame.Rect(sw // 2 - 110, sh - 72, 220, 46)
        self.rows     = get_top10_scores()
        self.stars    = [(random.randint(0, sw), random.randint(0, sh),
                          random.choice([1, 1, 2])) for _ in range(130)]

    def _draw_btn(self, rect, label, color, hover_color):
        mouse = pygame.mouse.get_pos()
        c = hover_color if rect.collidepoint(mouse) else color
        s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        s.fill((*c, 220))
        self.screen.blit(s, (rect.x, rect.y))
        pygame.draw.rect(self.screen, WHITE, rect, 2, border_radius=8)
        t = self.font.render(label, True, WHITE)
        self.screen.blit(t, (rect.centerx - t.get_width() // 2,
                              rect.centery - t.get_height() // 2))

    def _col_x(self, offset):
        return TABLE_X + offset

    def run(self):
        while True:
            self.clock.tick(60)
            sw, sh = SCREEN_WIDTH, SCREEN_HEIGHT
            cx = sw // 2

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return "BACK"
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.btn_back.collidepoint(event.pos):
                        return "BACK"

            # ── Background ─────────────────────────────────────
            self.screen.fill((6, 6, 14))
            for sx, sy, r in self.stars:
                pygame.draw.circle(self.screen, (50, 50, 85), (sx, sy), r)

            # ── Title ──────────────────────────────────────────
            title = self.font_lg.render("🏆  GLOBAL LEADERBOARD", True, GOLD)
            self.screen.blit(title, (cx - title.get_width() // 2, 32))

            pygame.draw.line(self.screen, ACCENT,
                             (TABLE_X, 96), (TABLE_X + TABLE_W, 96), 2)

            # ── Table header ───────────────────────────────────
            HDR_Y = 108
            for name, offset, _ in COLS:
                h = self.font_xs.render(name, True, CYAN)
                self.screen.blit(h, (self._col_x(offset), HDR_Y))

            pygame.draw.line(self.screen, GRAY,
                             (TABLE_X, HDR_Y + 20),
                             (TABLE_X + TABLE_W, HDR_Y + 20), 1)

            # ── Rows ───────────────────────────────────────────
            ROW_H    = 46
            ROW_Y0   = HDR_Y + 28
            medals   = {1: "🥇", 2: "🥈", 3: "🥉"}
            cur_name = (self.current_user["username"]
                        if self.current_user and not self.current_user.get("guest")
                        else None)

            for i, row in enumerate(self.rows):
                username, score, wave, played_at = row
                ry       = ROW_Y0 + i * ROW_H
                rank     = i + 1
                is_me    = (username == cur_name)

                # Row highlight for current user
                if is_me:
                    hs = pygame.Surface((TABLE_W, ROW_H - 4), pygame.SRCALPHA)
                    hs.fill((90, 65, 0, 90))
                    self.screen.blit(hs, (TABLE_X, ry))

                row_color = GOLD if is_me else (WHITE if rank <= 3 else LIGHT_GRAY)

                date_str  = played_at[:10] if played_at else "—"
                rank_str  = medals.get(rank, str(rank))

                data = [
                    (rank_str,           0),
                    (username[:20],      70),
                    (str(score),         310),
                    (str(wave),          440),
                    (date_str,           530),
                ]
                for txt, offset in data:
                    t = self.font_xs.render(txt, True, row_color)
                    self.screen.blit(t, (self._col_x(offset),
                                        ry + (ROW_H - t.get_height()) // 2))

                # Row separator
                pygame.draw.line(self.screen, (35, 35, 65),
                                 (TABLE_X, ry + ROW_H - 2),
                                 (TABLE_X + TABLE_W, ry + ROW_H - 2), 1)

            if not self.rows:
                empty = self.font.render("No scores yet — be the first!", True, GRAY)
                self.screen.blit(empty, (cx - empty.get_width() // 2, ROW_Y0 + 80))

            # ── Bottom separator + back button ─────────────────
            pygame.draw.line(self.screen, ACCENT,
                             (TABLE_X, sh - 90),
                             (TABLE_X + TABLE_W, sh - 90), 1)
            self._draw_btn(self.btn_back, "◀  BACK", (45, 45, 95), (70, 70, 140))

            hint = self.font_xs.render("ESC — Back", True, GRAY)
            self.screen.blit(hint, (cx - hint.get_width() // 2, sh - 18))

            pygame.display.flip()
