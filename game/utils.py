from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import pygame


def clamp(value: float, vmin: float, vmax: float) -> float:
    return max(vmin, min(vmax, value))


def sign(x: float) -> int:
    return -1 if x < 0 else (1 if x > 0 else 0)


def rects_collide(a: pygame.Rect, b: pygame.Rect) -> bool:
    return a.colliderect(b)


@dataclass
class Camera:
    x: float = 0.0
    y: float = 0.0
    width: int = 0
    height: int = 0

    def update(self, target: pygame.Rect, world_w: int, world_h: int, dt: float = 0.0) -> None:
        # Segue o alvo, centralizando (com limite do mundo).
        desired_x = target.centerx - self.width / 2
        desired_y = target.centery - self.height / 2

        desired_x = clamp(desired_x, 0, max(0, world_w - self.width))
        desired_y = clamp(desired_y, 0, max(0, world_h - self.height))

        # dt opcional para suavizar; para demo, suavização leve.
        if dt > 0:
            t = clamp(dt * 10.0, 0.0, 1.0)
            self.x = (1.0 - t) * self.x + t * desired_x
            self.y = (1.0 - t) * self.y + t * desired_y
        else:
            self.x = desired_x
            self.y = desired_y


def draw_text(
    surface: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    pos: tuple[int, int],
    color: tuple[int, int, int],
    outline_color: tuple[int, int, int] | None = (0, 0, 0),
    outline_px: int = 2,
    center: bool = False,
) -> pygame.Rect:
    img = font.render(text, True, color)

    if center:
        x, y = pos
        rect = img.get_rect(center=(x, y))
    else:
        rect = img.get_rect(topleft=pos)

    if outline_color is not None and outline_px > 0:
        # Contorno simples (4 direções) para melhorar legibilidade.
        for dx, dy in ((-outline_px, 0), (outline_px, 0), (0, -outline_px), (0, outline_px)):
            outline = font.render(text, True, outline_color)
            surface.blit(outline, rect.move(dx, dy))

    surface.blit(img, rect)
    return rect


def unique_sorted(seq: Iterable[int]) -> list[int]:
    return sorted(set(seq))

