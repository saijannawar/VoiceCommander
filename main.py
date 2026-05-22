"""
main.py — VoiceCommander Entry Point
Manages the global screen flow:
  Login → Home → Game → Game Over → (Leaderboard / retry / home)
"""
import pygame
import sys

from constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from database  import init_db
from engine.voice import start_voice_thread

from screens.login_screen       import LoginScreen
from screens.home_screen        import HomeScreen, HOME_PLAY, HOME_LEADERBOARD, HOME_QUIT
from screens.game_screen        import GameScreen
from screens.gameover_screen    import GameOverScreen, GO_RETRY, GO_LEADERBOARD, GO_HOME
from screens.leaderboard_screen import LeaderboardScreen


def main():
    # ── Init ──────────────────────────────────────────────────
    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Voice Commander: Final Battle  v2.0")
    clock = pygame.time.Clock()

    # Create / migrate database
    init_db()

    # Start voice recognition in background
    start_voice_thread()

    # ── Screen flow ───────────────────────────────────────────
    current_user = None

    # --- LOGIN ---
    result = LoginScreen(screen, clock).run()
    if result is None:
        pygame.quit(); sys.exit()
    current_user = result["user"] if not result.get("guest") else {"guest": True}

    while True:
        # --- HOME ---
        action = HomeScreen(screen, clock, current_user).run()

        if action is None or action == HOME_QUIT:
            break

        if action == HOME_LEADERBOARD:
            LeaderboardScreen(screen, clock, current_user).run()
            continue

        if action == HOME_PLAY:
            while True:
                # --- GAME ---
                result = GameScreen(screen, clock).run()
                if result is None:
                    break
                _, score, wave = result

                # --- GAME OVER ---
                go_action = GameOverScreen(screen, clock, current_user, score, wave).run()

                if go_action is None or go_action == GO_HOME:
                    break
                elif go_action == GO_LEADERBOARD:
                    LeaderboardScreen(screen, clock, current_user).run()
                    break
                elif go_action == GO_RETRY:
                    continue   # restart the game loop

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
