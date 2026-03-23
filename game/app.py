from __future__ import annotations

import sys
from dataclasses import dataclass

import pygame

from .scenes import ControlsScene, GameScene, MenuScene
from .settings import Settings


@dataclass
class AppAssets:
    font_title_cache: dict[str, pygame.Surface] | None = None

    def __post_init__(self) -> None:
        self.font_title_cache = {}

    def draw_castle_title(self, screen: pygame.Surface, t: float) -> None:
        # Arte vetorial simples (sem arquivos externos) para o estilo medieval.
        w, h = screen.get_size()
        mid_y = int(h * 0.25)

        # Bandeiras ao fundo
        flag_h = int(40 + 10 * (0.5 + 0.5 * pygame.math.sin(t * 1.2))) if hasattr(pygame.math, "sin") else int(45)
        for i, x in enumerate((w // 2 - 320, w // 2 + 280)):
            pole = pygame.Rect(x, mid_y - 140, 5, 210)
            pygame.draw.rect(screen, (80, 60, 40), pole)
            pygame.draw.polygon(
                screen,
                (110 + i * 25, 70, 150),
                [(x + 5, mid_y - 130), (x + 80, mid_y - 110), (x + 20, mid_y - 65)],
            )
            pygame.draw.rect(screen, (255, 210, 120), pygame.Rect(x + 15, mid_y - 80, 8, flag_h))

        # Silhueta do castelo
        base_y = mid_y + 40
        castle_w = 420
        left_x = w // 2 - castle_w // 2
        pygame.draw.rect(screen, (45, 35, 60), pygame.Rect(left_x, base_y, castle_w, 120))
        # Torres
        tower_1 = pygame.Rect(left_x + 70, base_y - 120, 90, 240)
        tower_2 = pygame.Rect(left_x + 250, base_y - 140, 90, 260)
        pygame.draw.rect(screen, (55, 45, 70), tower_1)
        pygame.draw.rect(screen, (55, 45, 70), tower_2)
        # Ameias
        for x in range(left_x, left_x + castle_w, 18):
            pygame.draw.rect(screen, (35, 25, 50), pygame.Rect(x, base_y + 5, 9, 18))

        # Portal central
        portal = pygame.Rect(w // 2 - 35, base_y + 35, 70, 90)
        pygame.draw.rect(screen, (20, 15, 30), portal, border_radius=8)
        pygame.draw.rect(screen, Settings.ROYAL_PURPLE, portal.inflate(-12, -12), 3, border_radius=6)

        # Luz pulsante no portal
        import math

        pulse = 0.5 + 0.5 * math.sin(t * 3.0)
        col = (255, int(200 + 55 * pulse), int(120 + 40 * pulse))
        pygame.draw.ellipse(screen, col, pygame.Rect(portal.x - 40, portal.y + 35, portal.w + 80, 30))


class GameApp:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(Settings.TITLE)

        self.settings = Settings
        self.screen = pygame.display.set_mode((Settings.WIDTH, Settings.HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 20)
        self.font_big = pygame.font.SysFont("arialblack", 34)

        self.time_total = 0.0
        self.smooth_camera = False

        self.assets = AppAssets()

        self.running = True
        self.scene: object | None = None
        self.set_scene("menu")

    def set_scene(self, name: str) -> None:
        if name == "menu":
            self.scene = MenuScene(self)
        elif name == "controls":
            self.scene = ControlsScene(self)
        elif name == "game":
            self.scene = GameScene(self)
        else:
            raise ValueError(f"Cena desconhecida: {name}")

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(Settings.FPS) / 1000.0
            self.time_total += dt

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if self.scene is not None:
                    self.scene.handle_event(event)

            if self.scene is not None:
                self.scene.update(dt)
                self.scene.draw()

            pygame.display.flip()

        pygame.quit()
        # Evita stack trace em alguns ambientes de aula
        sys.exit(0)


def run() -> None:
    GameApp().run()

