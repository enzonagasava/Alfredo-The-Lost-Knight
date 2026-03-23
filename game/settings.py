from __future__ import annotations


class Settings:
    # Janela
    WIDTH = 960
    HEIGHT = 540
    FPS = 60
    TITLE = "Alfredo: The Lost Knight"

    # Física / Mundo
    TILE = 48
    GRAVITY = 2400.0
    MOVE_ACCEL = 5200.0
    MOVE_MAX_SPEED = 420.0
    FRICTION = 3200.0

    JUMP_SPEED = 980.0

    # Jogador
    PLAYER_W = 28
    PLAYER_H = 46
    PLAYER_HP = 3
    SHOOT_COOLDOWN = 0.28
    PROJECTILE_SPEED = 720.0
    PROJECTILE_W = 10
    PROJECTILE_H = 6

    # Cenas
    MENU_BG = (10, 10, 18)
    HUD_COLOR = (230, 220, 200)

    # Cores (medieval)
    CASTLE_STONE_1 = (80, 72, 68)
    CASTLE_STONE_2 = (115, 104, 98)
    ROYAL_PURPLE = (78, 35, 110)
    GOLD = (214, 180, 60)
    BLOOD_RED = (170, 40, 40)
    GREEN = (70, 190, 90)

