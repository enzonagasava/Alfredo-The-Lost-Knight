from __future__ import annotations

import pygame

from .entities import Enemy, Player, Projectile
from .level import Level
from .settings import Settings
from .utils import Camera, draw_text


class Scene:
    def __init__(self, app: "GameApp") -> None:
        self.app = app

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, dt: float) -> None:
        pass

    def draw(self) -> None:
        pass


class MenuScene(Scene):
    def __init__(self, app: "GameApp") -> None:
        super().__init__(app)
        self.selected = 0
        self.options = ["Jogar", "Controles", "Sair"]
        self.t = 0.0

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % len(self.options)
            if event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % len(self.options)
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.selected == 0:
                    self.app.set_scene("game")
                elif self.selected == 1:
                    self.app.set_scene("controls")
                elif self.selected == 2:
                    self.app.running = False
            if event.key == pygame.K_ESCAPE:
                self.app.running = False

    def update(self, dt: float) -> None:
        self.t += dt

    def draw(self) -> None:
        screen = self.app.screen
        screen.fill(Settings.MENU_BG)

        # Moldura medieval (quadrantes).
        w, h = screen.get_size()
        pygame.draw.rect(screen, (40, 25, 55), pygame.Rect(40, 40, w - 80, h - 80), border_radius=12)
        pygame.draw.rect(screen, (120, 70, 160), pygame.Rect(55, 55, w - 110, h - 110), 3, border_radius=12)

        self.app.assets.draw_castle_title(screen, self.t)

        y = h // 2 - 40
        panel_left = 74
        panel_top = 170
        panel_w = 290
        panel_h = 248

        # Painel lateral esquerdo para comandos.
        pygame.draw.rect(screen, (28, 20, 40), pygame.Rect(panel_left, panel_top, panel_w, panel_h), border_radius=10)
        pygame.draw.rect(screen, (115, 90, 150), pygame.Rect(panel_left, panel_top, panel_w, panel_h), 2, border_radius=10)

        draw_text(
            screen,
            self.app.font_big,
            "Alfredo: The Lost Knight",
            (w // 2, y - 70),
            Settings.HUD_COLOR,
            outline_color=(10, 10, 20),
            center=True,
        )

        # Comandos obrigatórios na tela do menu
        controls = [
            "Setas / W,S - Navegar",
            "ENTER - Iniciar",
            "CTRL - Ataque corpo a corpo",
            "ESPAÇO/W - Pular (no jogo)",
            "ESC - Sair",
        ]
        draw_text(screen, self.app.font_big, "Comandos", (panel_left + 18, panel_top + 14), (220, 220, 230))
        for i, line in enumerate(controls):
            draw_text(screen, self.app.font, line, (panel_left + 18, panel_top + 62 + i * 34), (200, 210, 220))

        # Menu
        menu_x = w // 2 + 190
        start_y = h // 2 - 8
        for i, opt in enumerate(self.options):
            color = (255, 255, 255) if i == self.selected else (170, 170, 175)
            prefix = "> " if i == self.selected else "  "
            draw_text(screen, self.app.font_big, f"{prefix}{opt}", (menu_x, start_y + i * 58), color, center=True)


class ControlsScene(Scene):
    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.app.set_scene("menu")

    def draw(self) -> None:
        screen = self.app.screen
        screen.fill(Settings.MENU_BG)
        self.app.assets.draw_castle_title(screen, self.app.time_total)

        w, h = screen.get_size()
        draw_text(screen, self.app.font_big, "Controles", (w // 2, 90), Settings.HUD_COLOR, center=True)

        # Comandos do jogo (pedido do enunciado)
        lines = [
            "Setas / A, D - Mover",
            "Espaço ou W - Pular",
            "CTRL - Ataque corpo a corpo",
            "P - Pausar",
            "R - Reiniciar (na tela de fim)",
            "ESC - Voltar",
        ]
        for i, line in enumerate(lines):
            draw_text(screen, self.app.font, line, (w // 2, 160 + i * 40), (220, 220, 230), center=True)

        draw_text(screen, self.app.font, "Dica: os projéteis eliminam os inimigos.", (w // 2, h - 80), (180, 200, 230), center=True)

    def update(self, dt: float) -> None:
        pass


class GameScene(Scene):
    def __init__(self, app: "GameApp") -> None:
        super().__init__(app)
        self.level = Level()
        self.player = Player(self.level.data.player_spawn)
        self.enemies: list[Enemy] = [Enemy(s) for s in self.level.data.enemy_spawns]
        self.projectiles: list[Projectile] = []

        self.score = 0
        self.coins_collected = 0
        self.coins: list[pygame.Vector2] = list(self.level.data.coins)

        self.state = "playing"  # playing | paused | win | gameover
        self.win_t = 0.0
        self.pause_selected = 0
        self.pause_options = ["Reiniciar partida", "Ver comandos", "Sair da partida"]
        self.show_pause_controls = False

        self.camera = Camera(width=app.settings.WIDTH, height=app.settings.HEIGHT)

    def reset(self) -> None:
        self.level = Level()
        self.player = Player(self.level.data.player_spawn)
        self.enemies = [Enemy(s) for s in self.level.data.enemy_spawns]
        self.projectiles = []
        self.score = 0
        self.coins_collected = 0
        self.coins = list(self.level.data.coins)
        self.state = "playing"
        self.pause_selected = 0
        self.show_pause_controls = False

    def _activate_pause_option(self) -> None:
        selected = self.pause_options[self.pause_selected]
        if selected == "Reiniciar partida":
            self.reset()
            return
        if selected == "Ver comandos":
            self.show_pause_controls = not self.show_pause_controls
            return
        if selected == "Sair da partida":
            self.app.set_scene("menu")
            return

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:
                if self.state == "playing":
                    self.state = "paused"
                    self.pause_selected = 0
                    self.show_pause_controls = False
                elif self.state == "paused":
                    self.state = "playing"
                    self.show_pause_controls = False

            if self.state == "paused":
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.pause_selected = (self.pause_selected - 1) % len(self.pause_options)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.pause_selected = (self.pause_selected + 1) % len(self.pause_options)
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self._activate_pause_option()
                elif event.key == pygame.K_ESCAPE:
                    # ESC durante pausa volta ao jogo.
                    self.state = "playing"
                    self.show_pause_controls = False
                return

            if event.key == pygame.K_r and self.state in ("win", "gameover"):
                self.reset()

            if event.key == pygame.K_ESCAPE and self.state == "playing":
                self.state = "paused"
                self.pause_selected = 0
                self.show_pause_controls = False

            if event.key == pygame.K_ESCAPE and self.state in ("win", "gameover"):
                self.app.set_scene("menu")

    def update(self, dt: float) -> None:
        if self.state == "paused":
            return
        if self.state in ("win", "gameover"):
            self.win_t += dt
            return

        # Atualiza player/enemies/projéteis
        self.player.update(dt, self.level.data.solids, self.enemies, self.projectiles)

        for e in self.enemies:
            e.update(dt, self.level.data.solids, self.player)

        for p in self.projectiles:
            p.update(dt, self.level.data.solids, self.enemies)
        self.projectiles = [p for p in self.projectiles if p.alive]

        # Moedas
        remaining: list[pygame.Vector2] = []
        for c in self.coins:
            coin_rect = pygame.Rect(int(c.x - 10), int(c.y - 10), 20, 20)
            if self.player.rect.colliderect(coin_rect):
                self.score += 10
                self.coins_collected += 1
            else:
                remaining.append(c)
        self.coins = remaining

        # “Win”: alcançar a porta do castelo.
        # Não exige pontuação mínima para evitar bloqueio da conclusão da fase.
        if self.player.rect.colliderect(self.level.data.finish_rect):
            self.state = "win"
        elif self.player.hp <= 0:
            self.state = "gameover"

        # Camera
        self.camera.update(
            self.player.rect,
            self.level.data.world_w,
            self.level.data.world_h,
            dt=dt if self.app.smooth_camera else 0.0,
        )

        # Remove inimigos mortos (projéteis removem via hp)
        self.enemies = [e for e in self.enemies if e.alive]

    def draw_hud(self) -> None:
        screen = self.app.screen
        # HP
        hp_color = Settings.BLOOD_RED if self.player.hp <= 1 else (160, 220, 170)
        draw_text(screen, self.app.font, f"HP: {self.player.hp}/{Settings.PLAYER_HP}", (20, 16), hp_color)
        draw_text(screen, self.app.font, f"Score: {self.score}", (20, 44), (220, 220, 230))
        draw_text(screen, self.app.font, f"Moedas: {self.coins_collected}", (20, 72), (220, 220, 230))

        # Barra de cooldown/atualizações (bem simples)
        if self.player.shoot_cooldown > 0:
            bar_w = 180
            bar_x = 220
            bar_y = 70
            t = 1.0 - (self.player.shoot_cooldown / Settings.SHOOT_COOLDOWN)
            pygame.draw.rect(screen, (30, 30, 40), pygame.Rect(bar_x, bar_y, bar_w, 10), border_radius=5)
            pygame.draw.rect(screen, (110, 190, 240), pygame.Rect(bar_x, bar_y, int(bar_w * t), 10), border_radius=5)

    def draw_center_message(self, title: str, subtitle: str) -> None:
        screen = self.app.screen
        w, h = screen.get_size()
        draw_text(screen, self.app.font_big, title, (w // 2, h // 2 - 30), (255, 255, 255), center=True)
        draw_text(screen, self.app.font, subtitle, (w // 2, h // 2 + 20), (210, 210, 220), center=True)
        draw_text(screen, self.app.font, "R - Reiniciar | ESC - Menu", (w // 2, h // 2 + 55), (180, 190, 230), center=True)

    def draw_pause_menu(self) -> None:
        screen = self.app.screen
        w, h = screen.get_size()

        panel = pygame.Rect(w // 2 - 240, h // 2 - 150, 480, 300)
        pygame.draw.rect(screen, (20, 16, 32), panel, border_radius=12)
        pygame.draw.rect(screen, (135, 110, 170), panel, 2, border_radius=12)

        draw_text(screen, self.app.font_big, "Jogo Pausado", (w // 2, panel.y + 38), (240, 240, 250), center=True)

        for i, option in enumerate(self.pause_options):
            color = (255, 255, 255) if i == self.pause_selected else (175, 175, 185)
            prefix = "> " if i == self.pause_selected else "  "
            draw_text(
                screen,
                self.app.font,
                f"{prefix}{option}",
                (w // 2, panel.y + 122 + i * 34),
                color,
                center=True,
            )

        draw_text(screen, self.app.font, "ESC - Voltar ao jogo", (w // 2, panel.bottom - 28), (180, 190, 220), center=True)

        if self.show_pause_controls:
            controls_panel = pygame.Rect(panel.x - 250, panel.y, 230, panel.h)
            pygame.draw.rect(screen, (18, 16, 28), controls_panel, border_radius=12)
            pygame.draw.rect(screen, (110, 95, 150), controls_panel, 2, border_radius=12)
            draw_text(screen, self.app.font_big, "Comandos", (controls_panel.x + 14, controls_panel.y + 16), (230, 230, 240))
            lines = [
                "A/D ou Setas - mover",
                "Espaco ou W - pular",
                "CTRL - ataque corpo a corpo",
                "P ou ESC - pausar",
                "R - reiniciar (fim)",
            ]
            for i, line in enumerate(lines):
                draw_text(
                    screen,
                    self.app.font,
                    line,
                    (controls_panel.x + 14, controls_panel.y + 66 + i * 36),
                    (200, 210, 220),
                )

    def draw(self) -> None:
        screen = self.app.screen
        cam_offset = pygame.Vector2(self.camera.x, self.camera.y)
        self.level.draw(screen, cam_offset, self.coins)

        # Entidades
        for e in self.enemies:
            e.draw(screen, cam_offset)
        for p in self.projectiles:
            p.draw(screen, cam_offset)
        self.player.draw(screen, cam_offset)

        # Finish zone (visual ajuda no demo)
        fr = self.level.data.finish_rect
        fr2 = pygame.Rect(fr.x - cam_offset.x, fr.y - cam_offset.y, fr.w, fr.h)
        pygame.draw.rect(screen, (140, 90, 220), fr2, 2, border_radius=8)

        self.draw_hud()

        if self.state == "paused":
            overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            screen.blit(overlay, (0, 0))
            self.draw_pause_menu()
        elif self.state == "win":
            overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            screen.blit(overlay, (0, 0))
            pulse = 1.0 + 0.12 * pygame.math.Vector2(1, 0).length()
            _ = pulse
            self.draw_center_message("Vitória!", "Você destrancou o castelo")
        elif self.state == "gameover":
            overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            screen.blit(overlay, (0, 0))
            self.draw_center_message("Derrota", "Knight caiu no combate")


