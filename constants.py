"""
constants.py — Shared configuration for VoiceCommander
"""
import os

# ── Screen ──────────────────────────────────────────────────
SCREEN_WIDTH  = 1200
SCREEN_HEIGHT = 750
FPS           = 60

# ── Asset paths ─────────────────────────────────────────────
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

def asset(filename):
    return os.path.join(ASSETS_DIR, filename)

# ── Color Palette ────────────────────────────────────────────
WHITE       = (255, 255, 255)
BLACK       = (10,  10,  20 )
DARK        = (20,  20,  35 )
DARK2       = (30,  30,  50 )
GRAY        = (100, 100, 120)
LIGHT_GRAY  = (180, 180, 200)
RED         = (220, 50,  50 )
DARK_RED    = (140, 20,  20 )
GREEN       = (50,  220, 80 )
DARK_GREEN  = (20,  100, 40 )
BLUE        = (50,  120, 255)
CYAN        = (0,   220, 255)
YELLOW      = (255, 220, 0  )
ORANGE      = (255, 140, 0  )
PURPLE      = (180, 50,  220)
GOLD        = (255, 215, 0  )
TEAL        = (0,   180, 160)
PINK        = (255, 80,  160)

ACCENT      = (0,   200, 255)
HEALTH_G    = (40,  200, 80 )
HEALTH_Y    = (255, 200, 0  )
HEALTH_R    = (220, 50,  50 )

# ── Named Map Locations ───────────────────────────────────────
LOCATIONS = {
    "ridge":   (600, 130), "north":   (600, 130),
    "base":    (600, 610), "home":    (600, 610),
    "flank":   (160, 370), "left":    (160, 370),
    "center":  (600, 370),
    "outpost": (1040,370), "right":   (1040,370),
    "front":   (600, 210), "forward": (600, 210),
    "rear":    (600, 560), "back":    (600, 560),
}
