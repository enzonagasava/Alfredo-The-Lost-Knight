from __future__ import annotations

from dataclasses import dataclass

import pygame

from .settings import Settings


@dataclass
class Projectile:
    rect: pygame.Rect
    vel: pygame.Vector2
    alive: bool = True

    def update(self, dt: float, solids: list[pygame.Rect], enemies: list["Enemy"]) -> None:
        if not self.alive:
            return

        # Movimento horizontal para simplificar (projétil é “bolt” reta).
        self.rect.x += int(round(self.vel.x * dt))
        self.rect.y += int(round(self.vel.y * dt))

        for s in solids:
            if self.rect.colliderect(s):
                self.alive = False
                return

        for e in enemies:
            if e.alive and self.rect.colliderect(e.rect):
                e.take_damage(1)
                self.alive = False
                return

    def draw(self, screen: pygame.Surface, cam_offset: pygame.Vector2) -> None:
        r = pygame.Rect(self.rect.x - cam_offset.x, self.rect.y - cam_offset.y, self.rect.w, self.rect.h)
        pygame.draw.rect(screen, (255, 220, 90), r, border_radius=2)
        pygame.draw.rect(screen, (255, 245, 200), r.inflate(-4, -2), 1, border_radius=2)


class Player:
    def __init__(self, spawn: pygame.Vector2) -> None:
        self.rect = pygame.Rect(int(spawn.x - Settings.PLAYER_W / 2), int(spawn.y - Settings.PLAYER_H), Settings.PLAYER_W, Settings.PLAYER_H)
        self.pos = pygame.Vector2(self.rect.x, self.rect.y)
        self.vel = pygame.Vector2(0, 0)
        self.facing = 1  # 1 direita, -1 esquerda
        self.on_ground = False
        self.hp = Settings.PLAYER_HP
        self.invincible_t = 0.0
        self.shoot_cooldown = 0.0
        self.anim_t = 0.0
        self.attack_anim_t = 0.0

    def reset(self, spawn: pygame.Vector2) -> None:
        self.__init__(spawn)

    def take_hit(self, dmg: int) -> None:
        if self.invincible_t > 0 or self.hp <= 0:
            return
        self.hp -= dmg
        self.invincible_t = 1.0

    def _perform_melee_attack(self, enemies: list["Enemy"]) -> None:
        # Ataque corpo a corpo: arco curto na frente do cavaleiro.
        reach_w = 54
        reach_h = 34
        if self.facing >= 0:
            hitbox = pygame.Rect(self.rect.right - 2, self.rect.centery - 20, reach_w, reach_h)
        else:
            hitbox = pygame.Rect(self.rect.left - reach_w + 2, self.rect.centery - 20, reach_w, reach_h)

        for enemy in enemies:
            if enemy.alive and hitbox.colliderect(enemy.rect):
                enemy.take_damage(2)

    def update(
        self,
        dt: float,
        solids: list[pygame.Rect],
        enemies: list["Enemy"],
        projectiles: list[Projectile],
    ) -> None:
        keys = pygame.key.get_pressed()

        move_dir = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_dir -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_dir += 1

        if move_dir != 0:
            self.facing = move_dir

        jump = bool(keys[pygame.K_SPACE] or keys[pygame.K_w])
        # O enunciado pede `CTRL - Atirar`, então usamos CTRL esquerdo/direito.
        shoot = bool(keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL])
        _ = projectiles

        # Atualiza timers
        if self.shoot_cooldown > 0:
            self.shoot_cooldown = max(0.0, self.shoot_cooldown - dt)
        if self.invincible_t > 0:
            self.invincible_t = max(0.0, self.invincible_t - dt)
        if self.attack_anim_t > 0:
            self.attack_anim_t = max(0.0, self.attack_anim_t - dt)
        self.anim_t += dt

        # Movimento horizontal
        if move_dir != 0:
            self.vel.x += move_dir * Settings.MOVE_ACCEL * dt
        else:
            # Fricção
            if self.vel.x > 0:
                self.vel.x = max(0.0, self.vel.x - Settings.FRICTION * dt)
            elif self.vel.x < 0:
                self.vel.x = min(0.0, self.vel.x + Settings.FRICTION * dt)

        self.vel.x = max(-Settings.MOVE_MAX_SPEED, min(Settings.MOVE_MAX_SPEED, self.vel.x))

        # Pulo (apenas se estiver no chão)
        if jump and self.on_ground:
            self.vel.y = -Settings.JUMP_SPEED
            self.on_ground = False

        # Gravidade
        self.vel.y += Settings.GRAVITY * dt
        self.vel.y = min(self.vel.y, 1600.0)

        # --- Colisão e integração (axis by axis) ---
        # X
        self.pos.x += self.vel.x * dt
        self.rect.x = int(round(self.pos.x))
        hit_wall_x = False
        for s in solids:
            if not self.rect.colliderect(s):
                continue
            hit_wall_x = True
            if self.vel.x > 0:
                self.rect.right = s.left
            elif self.vel.x < 0:
                self.rect.left = s.right
        if hit_wall_x:
            self.pos.x = float(self.rect.x)
            self.vel.x = 0.0

        # Y
        self.pos.y += self.vel.y * dt
        self.rect.y = int(round(self.pos.y))
        hit_wall_y = False
        on_ground = False
        for s in solids:
            if not self.rect.colliderect(s):
                continue
            hit_wall_y = True
            if self.vel.y > 0:
                self.rect.bottom = s.top
                on_ground = True
            elif self.vel.y < 0:
                self.rect.top = s.bottom
        if hit_wall_y:
            self.pos.y = float(self.rect.y)
            # Se bateu em algo verticalmente, zera velocidade em Y.
            self.vel.y = 0.0
        self.on_ground = on_ground

        # --- Enemies (contato) ---
        for e in enemies:
            if e.alive and self.rect.colliderect(e.rect):
                self.take_hit(1)
                # Empurra o player para trás (melhora jogabilidade)
                self.vel.x = -self.facing * 180.0

        # --- Ataque corpo a corpo (CTRL) ---
        if shoot and self.shoot_cooldown <= 0.0:
            self.shoot_cooldown = 0.24
            self.attack_anim_t = 0.18
            self._perform_melee_attack(enemies)

    def _draw_pixel_knight(self, screen: pygame.Surface, r: pygame.Rect) -> None:
        # Sprite pixel-art detalhada desenhada por script (sem imagem externa).
        px = 3
        sprite_w, sprite_h = 22, 30
        surf = pygame.Surface((sprite_w * px, sprite_h * px), pygame.SRCALPHA)

        # Paleta
        c_outline = (10, 10, 12)
        c_steel_dark = (45, 52, 65)
        c_steel = (88, 102, 124)
        c_steel_light = (164, 178, 198)
        c_steel_spec = (210, 218, 230)
        c_red_dark = (112, 26, 24)
        c_red = (174, 45, 44)
        c_gold = (214, 168, 58)
        c_brown = (112, 74, 40)
        c_skin = (220, 182, 148)
        c_sword = (198, 208, 224)
        c_sword_edge = (244, 248, 252)

        def p(x: int, y: int, w: int = 1, h: int = 1, col: tuple[int, int, int] = c_outline) -> None:
            pygame.draw.rect(surf, col, pygame.Rect(x * px, y * px, w * px, h * px))

        # Estado da animação
        run_frame = int(self.anim_t * 11) % 2
        jumping = not self.on_ground
        attacking = self.attack_anim_t > 0.0

        # Capacete e cabeça
        p(8, 2, 6, 1, c_steel_dark)
        p(7, 3, 8, 3, c_steel)
        p(8, 4, 6, 1, c_steel_light)
        p(10, 6, 3, 2, c_skin)  # rosto
        p(12, 6, 2, 2, c_outline)  # viseira
        p(14, 3, 1, 2, c_steel_spec)  # brilho do elmo

        # Pluma
        p(11, 1, 2, 1, c_brown)
        p(12, 0, 2, 1, c_brown)
        p(13, 1, 1, 1, (146, 88, 52))

        # Ombreiras
        p(6, 8, 3, 2, c_steel_dark)
        p(13, 8, 3, 2, c_steel_dark)
        p(7, 8, 2, 1, c_steel_light)
        p(13, 8, 2, 1, c_steel_light)

        # Tronco com tabardo vermelho e emblema dourado
        p(8, 9, 6, 8, c_red_dark)
        p(9, 10, 4, 6, c_red)
        p(10, 11, 2, 2, c_gold)
        p(10, 13, 2, 2, c_gold)
        p(9, 15, 1, 2, c_steel_dark)  # dobra
        p(12, 15, 1, 2, c_steel_dark)

        # Braços
        p(6, 10, 2, 5, c_steel_dark)
        p(14, 10, 2, 5, c_steel_dark)
        p(6, 14, 2, 2, c_steel)

        # Escudo frontal (mais detalhado)
        p(15, 10, 4, 7, c_brown)
        p(16, 11, 2, 5, (92, 60, 30))
        p(17, 13, 1, 1, c_gold)

        # Cinto
        p(8, 17, 6, 1, c_gold)

        # Pernas e botas (variação de corrida/pulo)
        if jumping:
            p(8, 18, 3, 6, c_steel_dark)
            p(11, 18, 3, 6, c_steel_dark)
            p(8, 24, 3, 2, c_brown)
            p(11, 24, 3, 2, c_brown)
        elif run_frame == 0:
            p(8, 18, 3, 6, c_steel_dark)
            p(12, 18, 3, 5, c_steel_dark)
            p(8, 24, 4, 2, c_brown)
            p(12, 23, 4, 2, c_brown)
        else:
            p(8, 18, 3, 5, c_steel_dark)
            p(12, 18, 3, 6, c_steel_dark)
            p(8, 23, 4, 2, c_brown)
            p(12, 24, 4, 2, c_brown)

        # Espada (ataque corpo a corpo)
        if attacking:
            p(6, 11, 2, 1, c_brown)  # empunhadura
            p(4, 10, 2, 3, c_steel_dark)  # braço de ataque
            p(8, 11, 8, 1, c_sword)
            p(16, 10, 3, 1, c_sword_edge)
            p(16, 12, 3, 1, c_sword)
            # trilha de corte
            p(18, 9, 2, 1, (220, 240, 255))
            p(19, 10, 2, 1, (200, 230, 252))
        else:
            p(6, 12, 2, 1, c_brown)
            p(4, 13, 2, 1, c_sword)
            p(3, 14, 2, 1, c_sword)
            p(2, 15, 2, 1, c_sword_edge)

        if self.facing < 0:
            surf = pygame.transform.flip(surf, True, False)

        # Compensa margem transparente inferior da sprite para não parecer flutuando.
        draw_rect = surf.get_rect(midbottom=(r.centerx, r.bottom + 18))
        screen.blit(surf, draw_rect)

    def draw(self, screen: pygame.Surface, cam_offset: pygame.Vector2) -> None:
        r = pygame.Rect(self.rect.x - cam_offset.x, self.rect.y - cam_offset.y, self.rect.w, self.rect.h)
        # Pisca quando invencível
        if self.invincible_t > 0 and int(self.invincible_t * 12) % 2 == 0:
            return
        self._draw_pixel_knight(screen, r)


class Enemy:
    def __init__(self, spawn: pygame.Vector2) -> None:
        self.rect = pygame.Rect(int(spawn.x - 18), int(spawn.y - 34), 36, 42)
        self.pos = pygame.Vector2(self.rect.x, self.rect.y)
        self.vel = pygame.Vector2(140.0, 0.0)
        self.direction = -1
        self.speed = 110.0
        self.alive = True
        self.hp = 2
        self.on_ground = False
        self.flip_cooldown = 0.0

    def take_damage(self, dmg: int) -> None:
        self.hp -= dmg
        if self.hp <= 0:
            self.alive = False

    def update(self, dt: float, solids: list[pygame.Rect], player: Player) -> None:
        if not self.alive:
            return

        # Direção e velocidade horizontal
        if self.flip_cooldown > 0:
            self.flip_cooldown = max(0.0, self.flip_cooldown - dt)
        else:
            self.vel.x = self.direction * self.speed

        # Gravidade
        self.vel.y += Settings.GRAVITY * dt
        self.vel.y = min(self.vel.y, 1400.0)

        # X
        displacement_x = int(round(self.vel.x * dt))
        self.rect.x += displacement_x
        hit_wall = False
        for s in solids:
            if self.rect.colliderect(s):
                hit_wall = True
                if displacement_x > 0:
                    self.rect.right = s.left
                elif displacement_x < 0:
                    self.rect.left = s.right
        if hit_wall:
            self.direction *= -1
            self.flip_cooldown = 0.08
            self.vel.x = 0.0

        # Y
        displacement_y = int(round(self.vel.y * dt))
        self.rect.y += displacement_y
        on_ground = False
        for s in solids:
            if self.rect.colliderect(s):
                if displacement_y > 0:
                    self.rect.bottom = s.top
                    on_ground = True
                    self.vel.y = 0.0
                elif displacement_y < 0:
                    self.rect.top = s.bottom
                    self.vel.y = 0.0
        self.on_ground = on_ground
        self.pos.update(self.rect.x, self.rect.y)

        # “AI” simples: se player está perto na mesma faixa vertical, pode reduzir patrulha.
        dx = player.rect.centerx - self.rect.centerx
        if abs(dx) < 140 and self.on_ground:
            # Mantém direção para ficar jogável.
            self.direction = 1 if dx > 0 else -1

    def draw(self, screen: pygame.Surface, cam_offset: pygame.Vector2) -> None:
        if not self.alive:
            return
        r = pygame.Rect(self.rect.x - cam_offset.x, self.rect.y - cam_offset.y, self.rect.w, self.rect.h)
        pygame.draw.rect(screen, Settings.BLOOD_RED, r, border_radius=7)
        pygame.draw.rect(screen, (20, 10, 10), r, 2, border_radius=7)
        pygame.draw.circle(screen, (40, 20, 20), (r.centerx, r.top + 10), 8)

