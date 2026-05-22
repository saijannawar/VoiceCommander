"""
screens/gameover_screen.py — Game Over / Final Score screen
"""
import pygame
import random
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    WHITE, GRAY, LIGHT_GRAY, RED, GREEN, GOLD, CYAN, ORANGE, ACCENT
)
from database import save_score, is_personal_best

# Return codes
GO_RETRY       = "RETRY"
GO_LEADERBOARD = "LEADERBOARD"
GO_HOME        = "HOME"

# ── Layout constants ──────────────────────────────────────────
CARD_W  = 520
CARD_H  = 210
BTN_W   = 240
BTN_H   = 50
BTN_GAP = 12


class GameOverScreen:
    """
    Shows final score + wave, saves score to DB, highlights personal bests.
    Returns: GO_RETRY, GO_LEADERBOARD, GO_HOME, or None on quit.
    """

    def __init__(self, screen, clock, current_user, score, wave):
        self.screen       = screen
        self.clock        = clock
        self.current_user = current_user
        self.score        = score
        self.wave         = wave
        self.font_lg  = pygame.font.Font(None, 86)
        self.font     = pygame.font.Font(None, 40)
        self.font_sm  = pygame.font.Font(None, 26)
        self.font_xs  = pygame.font.Font(None, 22)

        sw, sh = SCREEN_WIDTH, SCREEN_HEIGHT
        cx = sw // 2

        # Score card centred vertically in upper half
        self.card_x = cx - CARD_W // 2
        self.card_y = 170

        # 3 stacked buttons starting below the card with breathing room
        btn_top = self.card_y + CARD_H + 50
        self.btn_retry = pygame.Rect(cx - BTN_W // 2, btn_top,                    BTN_W, BTN_H)
        self.btn_board = pygame.Rect(cx - BTN_W // 2, btn_top + BTN_H + BTN_GAP,  BTN_W, BTN_H)
        self.btn_home  = pygame.Rect(cx - BTN_W // 2, btn_top + (BTN_H + BTN_GAP) * 2, BTN_W, BTN_H)

        # Save score + detect personal best
        self.is_pb = False
        if current_user and not current_user.get("guest"):
            self.is_pb = is_personal_best(current_user["id"], score)
            save_score(current_user["id"], score, wave)

        self.stars = [(random.randint(0, sw), random.randint(0, sh),
                       random.choice([1, 1, 2])) for _ in range(130)]
        self.tick  = 0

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

    def run(self):
        while True:
            self.tick += 1
            self.clock.tick(60)
            sw, sh = SCREEN_WIDTH, SCREEN_HEIGHT
            cx     = sw // 2

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        return GO_RETRY
                    elif event.key == pygame.K_ESCAPE:
                        return GO_HOME
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.btn_retry.collidepoint(event.pos):
                        return GO_RETRY
                    elif self.btn_board.collidepoint(event.pos):
                        return GO_LEADERBOARD
                    elif self.btn_home.collidepoint(event.pos):
                        return GO_HOME

            # ── Background ─────────────────────────────────────
            self.screen.fill((22, 4, 4))
            for sx, sy, r in self.stars:
                pygame.draw.circle(self.screen, (55, 22, 22), (sx, sy), r)

            # ── Title ──────────────────────────────────────────
            title = self.font_lg.render("MISSION FAILED", True, RED)
            self.screen.blit(title, (cx - title.get_width() // 2, 66))

            pygame.draw.line(self.screen, RED,
                             (cx - 360, 148), (cx + 360, 148), 1)

            # ── Score card ─────────────────────────────────────
            cs = pygame.Surface((CARD_W, CARD_H), pygame.SRCALPHA)
            cs.fill((32, 8, 8, 225))
            self.screen.blit(cs, (self.card_x, self.card_y))
            pygame.draw.rect(self.screen, RED,
                             (self.card_x, self.card_y, CARD_W, CARD_H), 2, border_radius=14)

            # Score label (top of card)
            slbl = self.font_xs.render("FINAL SCORE", True, LIGHT_GRAY)
            self.screen.blit(slbl, (cx - slbl.get_width() // 2, self.card_y + 16))

            # Big score number
            score_t = self.font_lg.render(str(self.score), True, GOLD)
            self.screen.blit(score_t, (cx - score_t.get_width() // 2, self.card_y + 40))

            # Divider
            pygame.draw.line(self.screen, (80, 20, 20),
                             (self.card_x + 30, self.card_y + 138),
                             (self.card_x + CARD_W - 30, self.card_y + 138), 1)

            # Wave count
            wave_t = self.font.render(f"Waves Survived:  {max(0, self.wave - 1)}", True, CYAN)
            self.screen.blit(wave_t, (cx - wave_t.get_width() // 2, self.card_y + 154))

            # ── Status badge (personal best / saved / guest) ───
            badge_y = self.card_y + CARD_H + 14

            if self.is_pb:
                alpha = 185 + int(65 * abs(pygame.math.Vector2(1, 0).rotate(self.tick * 4).x))
                pb_t = self.font.render("🏆  NEW PERSONAL BEST!", True, GOLD)
                pb_t.set_alpha(alpha)
                self.screen.blit(pb_t, (cx - pb_t.get_width() // 2, badge_y))
            elif self.current_user and not self.current_user.get("guest"):
                sv = self.font_sm.render("✓  Score saved to your profile", True, GREEN)
                self.screen.blit(sv, (cx - sv.get_width() // 2, badge_y + 6))
            else:
                gs = self.font_sm.render("Login to save your scores!", True, ORANGE)
                self.screen.blit(gs, (cx - gs.get_width() // 2, badge_y + 6))

            # ── Divider above buttons ───────────────────────────
            pygame.draw.line(self.screen, (60, 20, 20),
                             (cx - 280, self.btn_retry.top - 16),
                             (cx + 280, self.btn_retry.top - 16), 1)

            # ── Buttons ────────────────────────────────────────
            self._draw_btn(self.btn_retry, "▶  PLAY AGAIN",   (28, 115, 48),  (45, 165, 70))
            self._draw_btn(self.btn_board, "🏆  LEADERBOARD",  (95, 72, 16),   (138, 105, 24))
            self._draw_btn(self.btn_home,  "⌂  HOME",          (45, 45, 115),  (70, 70, 155))

            # ── Hint ───────────────────────────────────────────
            hint = self.font_xs.render("SPACE — Play Again  ·  ESC — Home", True, GRAY)
            self.screen.blit(hint, (cx - hint.get_width() // 2, sh - 22))

            pygame.display.flip()
