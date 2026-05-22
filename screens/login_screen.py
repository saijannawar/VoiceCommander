"""
screens/login_screen.py — Login and Register UI screen
"""
import pygame
import random
from constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    WHITE, GRAY, LIGHT_GRAY,
    ACCENT, GOLD, CYAN, RED, GREEN, ORANGE
)
from database import login_user, register_user

# ── Layout constants ─────────────────────────────────────────
CARD_W   = 500
CARD_H   = 390
INPUT_W  = 420
INPUT_H  = 50
BTN_W    = 196
BTN_H    = 48


class InputBox:
    """A styled text input field."""
    def __init__(self, x, y, w, h, placeholder="", secret=False):
        self.rect        = pygame.Rect(x, y, w, h)
        self.placeholder = placeholder
        self.secret      = secret
        self.text        = ""
        self.active      = False
        self.cursor_tick = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key not in (pygame.K_RETURN, pygame.K_TAB):
                if len(self.text) < 30:
                    self.text += event.unicode

    def draw(self, surf, font):
        self.cursor_tick = (self.cursor_tick + 1) % 60
        border_color = ACCENT if self.active else GRAY
        border_w     = 2 if self.active else 1

        s = pygame.Surface((self.rect.w, self.rect.h), pygame.SRCALPHA)
        s.fill((20, 20, 50, 230) if self.active else (12, 12, 30, 180))
        surf.blit(s, (self.rect.x, self.rect.y))
        pygame.draw.rect(surf, border_color, self.rect, border_w, border_radius=8)

        display = ("●" * len(self.text)) if self.secret else self.text
        cursor  = "|" if (self.active and self.cursor_tick < 30) else " "
        show    = display + cursor if self.active else display

        if show.strip():
            t = font.render(show, True, WHITE)
        else:
            t = font.render(self.placeholder, True, GRAY)

        surf.blit(t, (self.rect.x + 14, self.rect.centery - t.get_height() // 2))


class LoginScreen:
    """
    Login / Register screen.
    Returns: {"user": {...}, "guest": False}  on login/register
             {"user": None,  "guest": True}   on guest play
             None                              on quit
    """

    def __init__(self, screen, clock):
        self.screen  = screen
        self.clock   = clock
        self.font_lg = pygame.font.Font(None, 74)
        self.font    = pygame.font.Font(None, 36)
        self.font_sm = pygame.font.Font(None, 24)

        sw, sh = SCREEN_WIDTH, SCREEN_HEIGHT
        cx = sw // 2

        # Card top-left
        self.card_x = cx - CARD_W // 2
        self.card_y = sh // 2 - CARD_H // 2 + 20   # slightly below center (title above)

        # Input boxes — horizontally centred inside card, 20px padding
        input_x = cx - INPUT_W // 2
        self.username_box = InputBox(input_x, self.card_y + 80,  INPUT_W, INPUT_H, "Enter username")
        self.password_box = InputBox(input_x, self.card_y + 175, INPUT_W, INPUT_H, "Enter password", secret=True)

        # Buttons row — LOGIN | REGISTER (side by side, centred)
        gap          = 10
        total_btn_w  = BTN_W * 2 + gap
        btn_row_x    = cx - total_btn_w // 2
        btn_row_y    = self.card_y + 270
        self.btn_login    = pygame.Rect(btn_row_x,           btn_row_y, BTN_W, BTN_H)
        self.btn_register = pygame.Rect(btn_row_x + BTN_W + gap, btn_row_y, BTN_W, BTN_H)

        # Guest button — full width, centred under the two buttons
        guest_w = total_btn_w
        self.btn_guest = pygame.Rect(cx - guest_w // 2, btn_row_y + BTN_H + 12, guest_w, BTN_H)

        self.message   = ""
        self.msg_color = RED
        self.stars     = self._make_stars()
        self.tick      = 0

    # ── Helpers ──────────────────────────────────────────────
    def _make_stars(self):
        return [
            (random.randint(0, SCREEN_WIDTH),
             random.randint(0, SCREEN_HEIGHT),
             random.choice([1, 1, 1, 2]))
            for _ in range(140)
        ]

    def _draw_btn(self, rect, label, color, hover_color):
        mouse = pygame.mouse.get_pos()
        c = hover_color if rect.collidepoint(mouse) else color
        s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        s.fill((*c, 215))
        self.screen.blit(s, (rect.x, rect.y))
        pygame.draw.rect(self.screen, WHITE, rect, 2, border_radius=8)
        t = self.font_sm.render(label, True, WHITE)
        self.screen.blit(t, (rect.centerx - t.get_width() // 2,
                              rect.centery - t.get_height() // 2))

    def _attempt_action(self, mode):
        u = self.username_box.text.strip()
        p = self.password_box.text

        if not u:
            self.message   = "Username cannot be empty."
            self.msg_color = ORANGE
            return None

        if mode == "login":
            user = login_user(u, p)
            if user:
                return user
            else:
                self.message   = "Invalid username or password."
                self.msg_color = RED
                return None
        else:
            ok, msg = register_user(u, p)
            if ok:
                return login_user(u, p)
            else:
                self.message   = msg
                self.msg_color = RED
                return None

    # ── Main loop ─────────────────────────────────────────────
    def run(self):
        """Main loop — returns result dict or None on quit."""
        while True:
            self.tick += 1
            self.clock.tick(60)
            sw, sh = SCREEN_WIDTH, SCREEN_HEIGHT
            cx     = sw // 2

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None

                self.username_box.handle_event(event)
                self.password_box.handle_event(event)

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        user = self._attempt_action("login")
                        if user:
                            return {"user": user, "guest": False}
                    elif event.key == pygame.K_TAB:
                        # Toggle focus between username / password
                        if self.username_box.active:
                            self.username_box.active = False
                            self.password_box.active = True
                        else:
                            self.password_box.active = False
                            self.username_box.active = True

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.btn_login.collidepoint(event.pos):
                        user = self._attempt_action("login")
                        if user:
                            return {"user": user, "guest": False}
                    elif self.btn_register.collidepoint(event.pos):
                        user = self._attempt_action("register")
                        if user:
                            return {"user": user, "guest": False}
                    elif self.btn_guest.collidepoint(event.pos):
                        return {"user": None, "guest": True}

            # ── Draw background ────────────────────────────────
            self.screen.fill((6, 6, 14))
            for sx, sy, r in self.stars:
                pygame.draw.circle(self.screen, (55, 55, 95), (sx, sy), r)

            # ── Title (above card) ─────────────────────────────
            title = self.font_lg.render("VOICE COMMANDER", True, GOLD)
            self.screen.blit(title, (cx - title.get_width() // 2, 55))

            sub = self.font_sm.render("Final Battle  ·  v2.0", True, CYAN)
            self.screen.blit(sub, (cx - sub.get_width() // 2, 130))

            pygame.draw.line(self.screen, ACCENT,
                             (cx - 280, 158), (cx + 280, 158), 1)

            # ── Card ───────────────────────────────────────────
            card_surf = pygame.Surface((CARD_W, CARD_H), pygame.SRCALPHA)
            card_surf.fill((16, 16, 42, 220))
            self.screen.blit(card_surf, (self.card_x, self.card_y))
            pygame.draw.rect(self.screen, ACCENT,
                             (self.card_x, self.card_y, CARD_W, CARD_H), 2, border_radius=14)

            # Card title
            ct = self.font.render("SIGN IN / REGISTER", True, CYAN)
            self.screen.blit(ct, (cx - ct.get_width() // 2, self.card_y + 22))
            pygame.draw.line(self.screen, (40, 40, 80),
                             (self.card_x + 20, self.card_y + 58),
                             (self.card_x + CARD_W - 20, self.card_y + 58), 1)

            # Field labels (left-aligned with input boxes)
            input_x = cx - INPUT_W // 2
            for lbl, y in [("USERNAME", self.card_y + 62),
                            ("PASSWORD", self.card_y + 157)]:
                lt = self.font_sm.render(lbl, True, LIGHT_GRAY)
                self.screen.blit(lt, (input_x, y))

            # Input fields
            self.username_box.draw(self.screen, self.font)
            self.password_box.draw(self.screen, self.font)

            # Buttons
            self._draw_btn(self.btn_login,    "LOGIN",        (25, 85, 175),  (45, 120, 215))
            self._draw_btn(self.btn_register, "REGISTER",     (40, 130, 55),  (60, 170, 75))
            self._draw_btn(self.btn_guest,    "PLAY AS GUEST",(65, 65, 85),   (95, 95, 115))

            # Tip line between login/register and guest
            tip = self.font_sm.render("──── or ────", True, (60, 60, 90))
            self.screen.blit(tip, (cx - tip.get_width() // 2,
                                   self.btn_login.bottom + 4))

            # Message
            if self.message:
                mt = self.font_sm.render(self.message, True, self.msg_color)
                self.screen.blit(mt, (cx - mt.get_width() // 2,
                                      self.btn_guest.bottom + 12))

            # TAB hint at bottom
            hint = self.font_sm.render("TAB — switch fields  ·  ENTER — login", True, GRAY)
            self.screen.blit(hint, (cx - hint.get_width() // 2, sh - 28))

            pygame.display.flip()
