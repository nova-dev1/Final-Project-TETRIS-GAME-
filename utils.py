# utils.py
# Helper functions for Tetris

import pygame

def draw_text_center(surface, text, font, color, x, y):
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=(x, y))
    surface.blit(rendered, rect)

def get_level_speed(level, base_speed=500):
    return max(50, base_speed - (level-1)*50)

def calculate_score(cleared):
    if cleared == 1:
        return 100
    elif cleared == 2:
        return 300
    elif cleared == 3:
        return 500
    elif cleared >= 4:
        return 800
    return 0

# Arcade Mode
KEY_BONUS = 500

def keys_required_for_level(level):
    if level == 1:
        return 5
    elif level == 2:
        return 7
    elif level == 3:
        return 10
    else:
        return 12