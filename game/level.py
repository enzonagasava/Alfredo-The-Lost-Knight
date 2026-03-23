from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import math
import pygame

from .settings import Settings


@dataclass
class LevelData:
    world_w: int
    world_h: int
    solids: list[pygame.Rect]
    coins: list[pygame.Vector2]
    enemy_spawns: list[pygame.Vector2]
    player_spawn: pygame.Vector2
    finish_rect: pygame.Rect


class Level:
    def __init__(self) -> None:
        self.data = self._generate()
        self._finish_glow_t = 0.0

    def _add_rect(self, solids: list[pygame.Rect], x_tiles: int, y_tiles: int, w_tiles: int, h_tiles: int) -> None:
        solids.append(
            pygame.Rect(
                x_tiles * Settings.TILE,
                y_tiles * Settings.TILE,
                w_tiles * Settings.TILE,
                h_tiles * Settings.TILE,
            )
        )

    def _generate(self) -> LevelData:
        tile = Settings.TILE
        width_tiles = 80
        height_tiles = 14

        world_w = width_tiles * tile
        world_h = height_tiles * tile

        solids: list[pygame.Rect] = []

        floor_y = height_tiles - 2
        # Paredões laterais (segura o jogador na demo).
        self._add_rect(solids, 0, floor_y - 6, 1, 7)
        self._add_rect(solids, width_tiles - 1, floor_y - 6, 1, 7)
        # Chão contínuo
        self._add_rect(solids, 1, floor_y, width_tiles - 2, 1)

        # Plataformas (blocos) - “medieval” com alturas variadas.
        platforms = [
            (6, floor_y - 4, 6, 1),
            (16, floor_y - 3, 6, 1),
            (26, floor_y - 6, 5, 1),
            (33, floor_y - 4, 6, 1),
            (43, floor_y - 5, 5, 1),
            (51, floor_y - 3, 7, 1),
            (62, floor_y - 6, 6, 1),
            (71, floor_y - 4, 6, 1),
        ]
        for x, y, w, h in platforms:
            self._add_rect(solids, x, y, w, h)

        # Algumas “torres” curtas (para dar ritmo de jogo).
        towers = [(10, floor_y - 2, 2, 2), (58, floor_y - 2, 2, 2), (44, floor_y - 2, 2, 2)]
        for x, y, w, h in towers:
            self._add_rect(solids, x, y, w, h)

        # Moedas espalhadas (centros alinhados ao tile).
        coins: list[pygame.Vector2] = []
        coin_points: list[tuple[int, int]] = [
            (7, floor_y - 5),
            (10, floor_y - 5),
            (18, floor_y - 4),
            (22, floor_y - 4),
            (27, floor_y - 7),
            (30, floor_y - 7),
            (34, floor_y - 5),
            (37, floor_y - 5),
            (44, floor_y - 6),
            (48, floor_y - 6),
            (53, floor_y - 4),
            (56, floor_y - 4),
            (63, floor_y - 7),
            (66, floor_y - 7),
            (72, floor_y - 5),
            (74, floor_y - 5),
        ]
        for cx, cy in coin_points:
            coins.append(pygame.Vector2(cx * tile + tile / 2, cy * tile + tile / 2))

        # Inimigos patrulhando em plataformas.
        enemy_spawns: list[pygame.Vector2] = []
        enemy_points: list[tuple[int, int]] = [
            (12, floor_y - 3),
            (20, floor_y - 2),
            (28, floor_y - 7),
            (35, floor_y - 5),
            (45, floor_y - 6),
            (54, floor_y - 4),
            (66, floor_y - 7),
            (73, floor_y - 5),
        ]
        for ex, ey in enemy_points:
            enemy_spawns.append(pygame.Vector2(ex * tile + tile / 2, ey * tile + tile / 2))

        player_spawn = pygame.Vector2(2 * tile + tile / 2, (floor_y - 1) * tile + 4)

        # Porta do castelo (final).
        door_x = width_tiles - 8
        door_y = floor_y - 2
        finish_rect = pygame.Rect(door_x * tile, door_y * tile, 4 * tile, 2 * tile)

        return LevelData(
            world_w=world_w,
            world_h=world_h,
            solids=solids,
            coins=coins,
            enemy_spawns=enemy_spawns,
            player_spawn=player_spawn,
            finish_rect=finish_rect,
        )

    def draw_background(self, screen: pygame.Surface, cam_offset: pygame.Vector2) -> None:
        w, h = screen.get_size()
        # Céu com gradiente simples (pixel a pixel pode ser pesado; então desenhamos faixas).
        top = (18, 22, 42)
        bottom = (6, 9, 18)
        for i in range(0, h, 6):
            t = i / max(1, h)
            col = (
                int(top[0] * (1 - t) + bottom[0] * t),
                int(top[1] * (1 - t) + bottom[1] * t),
                int(top[2] * (1 - t) + bottom[2] * t),
            )
            pygame.draw.rect(screen, col, pygame.Rect(0, i, w, 6))

        # “Brilho” do castelo ao fundo.
        horizon_y = int(h * 0.78)
        glow = pygame.Surface((w, 140), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (120, 80, 40, 80), pygame.Rect(-200, 40, w + 400, 120))
        screen.blit(glow, (0, horizon_y - 20))

        # Silhuetas de muralhas (depende só do offset de X).
        base_y = horizon_y - 20
        for i in range(0, 10):
            x = int(i * 280 - (cam_offset.x * 0.2)) % (w + 240) - 120
            pygame.draw.polygon(
                screen,
                (32, 26, 40),
                [(x, base_y), (x + 80, base_y), (x + 95, base_y - 70), (x + 10, base_y - 40)],
            )

    def _draw_stone_platform(self, screen: pygame.Surface, world_rect: pygame.Rect, cam_offset: pygame.Vector2) -> None:
        draw_rect = pygame.Rect(
            int(world_rect.x - cam_offset.x),
            int(world_rect.y - cam_offset.y),
            world_rect.w,
            world_rect.h,
        )
        if draw_rect.w <= 0 or draw_rect.h <= 0:
            return

        # Base da pedra
        pygame.draw.rect(screen, Settings.CASTLE_STONE_1, draw_rect)
        pygame.draw.rect(screen, (45, 40, 38), draw_rect, 2)

        # Divisões de "tijolos" com offset de linhas alternadas.
        brick_h = 16
        half_w = max(12, Settings.TILE // 2)
        full_w = Settings.TILE
        joint_color = (62, 56, 52)

        row_idx = 0
        for y in range(draw_rect.top + 3, draw_rect.bottom - 2, brick_h):
            offset = 0 if row_idx % 2 == 0 else half_w
            pygame.draw.line(screen, joint_color, (draw_rect.left + 2, y), (draw_rect.right - 2, y), 1)

            x = draw_rect.left + 2 + offset
            while x < draw_rect.right - 2:
                pygame.draw.line(screen, joint_color, (x, y - brick_h + 1), (x, y), 1)
                x += full_w
            row_idx += 1

        # Ruído visual simples para textura (pedra gasta).
        for j in range(10):
            seed = (world_rect.x * 31 + world_rect.y * 17 + j * 97) & 255
            px = draw_rect.left + 4 + (seed % max(1, draw_rect.w - 8))
            py = draw_rect.top + 4 + ((seed * 3) % max(1, draw_rect.h - 8))
            tone = 70 + (seed % 35)
            screen.set_at((px, py), (tone, tone - 5, tone - 8))

        # Borda superior com leve brilho para profundidade.
        top_edge = pygame.Rect(draw_rect.x + 2, draw_rect.y + 2, max(0, draw_rect.w - 4), 4)
        pygame.draw.rect(screen, Settings.CASTLE_STONE_2, top_edge)

    def draw(self, screen: pygame.Surface, cam_offset: pygame.Vector2, coin_positions: Iterable[pygame.Vector2]) -> None:
        self.draw_background(screen, cam_offset)

        # Sólidos (blocos do mundo)
        for s in self.data.solids:
            self._draw_stone_platform(screen, s, cam_offset)

        # Moedas
        for c in coin_positions:
            x = int(c.x - cam_offset.x)
            y = int(c.y - cam_offset.y)
            pygame.draw.circle(screen, Settings.GOLD, (x, y), 9)
            pygame.draw.circle(screen, (255, 220, 110), (x - 3, y - 3), 3)

        # Porta do castelo (final)
        self._finish_glow_t += 0.016
        r = pygame.Rect(
            self.data.finish_rect.x - cam_offset.x,
            self.data.finish_rect.y - cam_offset.y,
            self.data.finish_rect.w,
            self.data.finish_rect.h,
        )
        pygame.draw.rect(screen, Settings.ROYAL_PURPLE, r, border_radius=8)
        pygame.draw.rect(screen, (255, 215, 90), r.inflate(-12, -12), 2, border_radius=8)
        # Brilho pulsante
        pulse = 0.5 + 0.5 * math.sin(self._finish_glow_t * 2.2)
        pygame.draw.rect(screen, (255, 240, 160), r.inflate(-18, -18), 1)
        pygame.draw.rect(
            screen,
            (255, 220, 90),
            pygame.Rect(r.x + 10, r.y + 8, int(r.w * 0.25), int(r.h - 16)),
        )

