# main.py 
import pygame
import sys
from shapes import Tetromino, random_tetromino
import grid as g
import utils
import random
import math

# --- Constants ---
CELL_SIZE = 30
NEXT_CELL_SIZE = 20
COLS = 10
ROWS = 20
WINDOW_WIDTH = CELL_SIZE * COLS + 150
WINDOW_HEIGHT = CELL_SIZE * ROWS
FPS = 60
BASE_FALL_SPEED = 500
KEY_COLOR = (255, 215, 0)  # Gold
KEY_SPAWN_MIN_MS = 30000
KEY_SPAWN_MAX_MS = 45000

# Colors
BG_COLOR = (0, 0, 0)
TEXT_COLOR = (255, 255, 255)
HIGHLIGHT_COLOR = (255, 255, 255)
BUTTON_COLOR = (70, 70, 70)
BUTTON_HOVER = (150, 150, 150)

# Visual progression per level
LEVEL_BG_COLORS = [
    (0, 0, 0),        # Level 1: classic black
    (10, 10, 30),     # Level 2: deep blue tint
    (10, 30, 20),     # Level 3: teal tint
    (30, 10, 10),     # Level 4: dark red tint
    (40, 15, 40)      # Level 5+: purple tint
]

# level color
def bg_color_for_level(level):
    idx = min(level - 1, len(LEVEL_BG_COLORS) - 1)
    return LEVEL_BG_COLORS[idx]

# --- Initialize Pygame ---
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Tetris Ultimate")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 24)

# --- Load Sounds ---
def load_sound(path):
    try:
        return pygame.mixer.Sound(path)
    except:
        return None

place_sound = load_sound("sounds/place.wav")
line_clear_sound = load_sound("sounds/clear.wav")
game_over_sound = load_sound("sounds/gameover.wav")
try:
    pygame.mixer.music.load("sounds/background.mp3")
    music_available = True
except:
    music_available = False
key_spawn_sound = load_sound("sounds/key_spawn.wav")
key_collect_sound = load_sound("sounds/key_collect.wav")

# --- Global Variables ---
music_on = True
muted = False

# --- Menu Functions ---
def draw_button(rect, text, hover=False):
    color = BUTTON_HOVER if hover else BUTTON_COLOR
    pygame.draw.rect(screen, color, rect)
    utils.draw_text_center(screen, text, font, (255,255,255),
                           rect.x + rect.width//2, rect.y + rect.height//2)

def main_menu():
    global music_on
    start_button = pygame.Rect(WINDOW_WIDTH//2-75, 150, 150, 50)
    settings_button = pygame.Rect(WINDOW_WIDTH//2-75, 220, 150, 50)
    quit_button = pygame.Rect(WINDOW_WIDTH//2-75, 290, 150, 50)

    in_menu = True
    while in_menu:
        screen.fill(BG_COLOR)
        mouse_pos = pygame.mouse.get_pos()

        draw_button(start_button, "Start", start_button.collidepoint(mouse_pos))
        draw_button(settings_button, f"Music: {'On' if music_on else 'Off'}",
                    settings_button.collidepoint(mouse_pos))
        draw_button(quit_button, "Quit", quit_button.collidepoint(mouse_pos))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if start_button.collidepoint(event.pos):
                    in_menu = False
                    play_game()
                elif settings_button.collidepoint(event.pos):
                    music_on = not music_on
                    if music_on and music_available:
                        try: pygame.mixer.music.play(-1)
                        except: pass
                    elif music_available:
                        pygame.mixer.music.stop()
                elif quit_button.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

# --- Game Functions ---
def flash_rows(rows, grid, draw_window):
    original_colors = [[grid[r][c] for c in range(COLS)] for r in rows]
    for _ in range(3):
        for idx, r in enumerate(rows):
            for c in range(COLS):
                grid[r][c] = HIGHLIGHT_COLOR
        draw_window()
        pygame.time.delay(50)
        for idx, r in enumerate(rows):
            for c in range(COLS):
                grid[r][c] = original_colors[idx][c]
        draw_window()
        pygame.time.delay(50)

def play_game():
    global music_on, muted

    if music_on and not muted and music_available:
        try: pygame.mixer.music.play(-1)
        except: pass

    grid = g.create_grid()
    current_piece = random_tetromino()
    next_piece = random_tetromino()
    fall_time = 0
    score = 0

# Arcade mode
    level = 1
    fall_speed = utils.get_level_speed(level, BASE_FALL_SPEED)
    keys_in_level = 0
    keys_total = 0
    required_keys = utils.keys_required_for_level(level)
    key = None  
    key_spawn_elapsed = 0
    next_key_spawn_ms = random.randint(KEY_SPAWN_MIN_MS, KEY_SPAWN_MAX_MS)
    game_over = False
    paused = False
    particles = []  
    float_texts = []  
    glow_timer_ms = 0  

    def draw_window_game():
        screen.fill(bg_color_for_level(level))
        g.draw_grid(screen, grid, CELL_SIZE)
        for x, y in current_piece.get_cells():
            if y >= 0:
                pygame.draw.rect(screen, current_piece.color,
                                 (x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE))
                pygame.draw.rect(screen, (50,50,50),
                                 (x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)
        # draw key if present
        if key is not None:
            kx, ky = key
            if 0 <= ky < ROWS and 0 <= kx < COLS:
                inset = int(CELL_SIZE*0.2)
                rect = (kx*CELL_SIZE+inset, ky*CELL_SIZE+inset,
                        CELL_SIZE-2*inset, CELL_SIZE-2*inset)
                pygame.draw.rect(screen, KEY_COLOR, rect)
                pygame.draw.rect(screen, (50,50,50), rect, 2)
        start_x = CELL_SIZE*COLS + 40
        start_y = 120
        for r in range(len(next_piece.matrix)):
            for c in range(len(next_piece.matrix[r])):
                if next_piece.matrix[r][c]:
                    pygame.draw.rect(screen, next_piece.color,
                                     (start_x + c*NEXT_CELL_SIZE,
                                      start_y + r*NEXT_CELL_SIZE,
                                      NEXT_CELL_SIZE, NEXT_CELL_SIZE))
                    pygame.draw.rect(screen, (50,50,50),
                                     (start_x + c*NEXT_CELL_SIZE,
                                      start_y + r*NEXT_CELL_SIZE,
                                      NEXT_CELL_SIZE, NEXT_CELL_SIZE), 1)
        score_text = font.render(f"Score: {score}", True, TEXT_COLOR)
        level_text = font.render(f"Level: {level}", True, TEXT_COLOR)
        keys_text = font.render(f"Keys: {keys_in_level} / {required_keys}", True, TEXT_COLOR)
        screen.blit(score_text, (CELL_SIZE*COLS + 20, 20))
        screen.blit(level_text, (CELL_SIZE*COLS + 20, 60))
        screen.blit(keys_text, (CELL_SIZE*COLS + 20, 100))

        # draw particles
        for p in particles:
            pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), max(1, int(p["life"]//80)))

        # draw floating texts
        for ft in float_texts:
            alpha_ratio = max(0.0, min(1.0, ft["life"]/800.0))
            text_surface = font.render(ft["text"], True, KEY_COLOR)
            text_surface.set_alpha(int(255 * alpha_ratio))
            screen.blit(text_surface, (int(ft["x"]), int(ft["y"])) )

        # brief glow overlay
        if glow_timer_ms > 0:
            overlay = pygame.Surface((CELL_SIZE*COLS, CELL_SIZE*ROWS), pygame.SRCALPHA)
            overlay.fill((255, 215, 0, 40))
            screen.blit(overlay, (0, 0))

        if paused:
            utils.draw_text_center(screen, "PAUSED", font, (255,0,0),
                                   WINDOW_WIDTH//2, WINDOW_HEIGHT//2)
            main_menu_btn = pygame.Rect(WINDOW_WIDTH//2-75, WINDOW_HEIGHT//2+40, 150, 50)
            draw_button(main_menu_btn, "Main Menu")
        pygame.display.update()
        return locals()

    def spawn_particles_at_cell(cell_x, cell_y, count=20):
        nonlocal particles
        cx = cell_x * CELL_SIZE + CELL_SIZE // 2
        cy = cell_y * CELL_SIZE + CELL_SIZE // 2
        for _ in range(count):
            angle = random.uniform(0, 6.28318)
            speed = random.uniform(0.05, 0.20) * CELL_SIZE
            vx = speed * math.cos(angle)
            vy = speed * math.sin(angle)
            particles.append({
                "x": cx,
                "y": cy,
                "vx": vx,
                "vy": vy,
                "life": 800,  # ms
                "color": KEY_COLOR
            })

    def update_particles(dt_ms):
        nonlocal particles
        for p in particles:
            p["x"] += p["vx"] * (dt_ms / 1000.0)
            p["y"] += p["vy"] * (dt_ms / 1000.0)
            p["life"] -= dt_ms
        particles = [p for p in particles if p["life"] > 0]

    def add_float_text(text, cell_x, cell_y):
        nonlocal float_texts
        x = cell_x * CELL_SIZE + CELL_SIZE // 2
        y = cell_y * CELL_SIZE + CELL_SIZE // 2
        float_texts.append({"text": text, "x": x, "y": y, "life": 800})

    def update_float_texts(dt_ms):
        nonlocal float_texts
        for ft in float_texts:
            ft["y"] -= 0.05 * CELL_SIZE * (dt_ms / 1000.0)
            ft["life"] -= dt_ms
        float_texts = [ft for ft in float_texts if ft["life"] > 0]

    def process_lock(rows_before):
        nonlocal current_piece, next_piece, score, level, fall_speed, game_over, key, keys_in_level, keys_total, required_keys
        g.lock_piece(current_piece, grid)
        if place_sound and not muted:
            place_sound.play()
        if rows_before:
            flash_rows(rows_before, grid, draw_window_game)
            cleared = g.clear_full_rows(grid)
            if line_clear_sound and not muted:
                line_clear_sound.play()
            points = utils.calculate_score(cleared)
            score += points
            # Key collection: if key in any cleared row, award bonus and progress
            if key is not None:
                kx, ky = key
                if ky in rows_before:
                    score += utils.KEY_BONUS
                    keys_in_level += 1
                    keys_total += 1
                    if key_collect_sound and not muted:
                        key_collect_sound.play()
                    spawn_particles_at_cell(kx, ky)
                    add_float_text("+500", kx, ky)
                    glow_timer_ms = 400
                    key = None
                    # check level progression via keys
                    if keys_in_level >= required_keys:
                        level += 1
                        keys_in_level = 0
                        required_keys = utils.keys_required_for_level(level)
                        fall_speed = utils.get_level_speed(level, BASE_FALL_SPEED)
        current_piece = next_piece
        next_piece = random_tetromino()
        if not g.valid_position(current_piece, grid):
            game_over = True
            if game_over_sound and not muted:
                game_over_sound.play()

    clock = pygame.time.Clock()

    while not game_over:
        dt = clock.tick(FPS)
        if not paused:
            fall_time += dt
            if key is None:
                key_spawn_elapsed += dt
                if key_spawn_elapsed >= next_key_spawn_ms:
                    lower_start = ROWS * 2 // 3
                    middle_start = ROWS // 3
                    if random.random() < 0.7:
                        start_row, end_row = lower_start, ROWS
                    else:
                        start_row, end_row = middle_start, lower_start
                    empty_cells = [(c, r) for r in range(start_row, end_row) for c in range(COLS) if grid[r][c] is None]
                    if not empty_cells:
                        empty_cells = [(c, r) for r in range(ROWS) for c in range(COLS) if grid[r][c] is None]
                    if empty_cells:
                        key = random.choice(empty_cells)
                    else:
                        key = (random.randrange(COLS), random.randrange(ROWS))
                    key_spawn_elapsed = 0
                    next_key_spawn_ms = random.randint(KEY_SPAWN_MIN_MS, KEY_SPAWN_MAX_MS)
                    if key_spawn_sound and not muted:
                        key_spawn_sound.play()
            update_particles(dt)
            update_float_texts(dt)
            if glow_timer_ms > 0:
                glow_timer_ms = max(0, glow_timer_ms - dt)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT and not paused:
                    current_piece.move(-1, 0)
                    if not g.valid_position(current_piece, grid):
                        current_piece.move(1, 0)
                elif event.key == pygame.K_RIGHT and not paused:
                    current_piece.move(1, 0)
                    if not g.valid_position(current_piece, grid):
                        current_piece.move(-1, 0)
                elif event.key == pygame.K_DOWN and not paused:
                    current_piece.move(0, 1)
                    if not g.valid_position(current_piece, grid):
                        current_piece.move(0, -1)
                elif event.key == pygame.K_UP and not paused:
                    rotated = current_piece.clone_with_rotation()
                    if g.valid_position(rotated, grid):
                        current_piece.rotate()
                elif event.key == pygame.K_SPACE and not paused:
                    # Hard drop: move piece down until it collides, then lock
                    while True:
                        current_piece.move(0, 1)
                        if not g.valid_position(current_piece, grid):
                            current_piece.move(0, -1)
                            rows_before = [i for i, row in enumerate(grid) if None not in row]
                            process_lock(rows_before)
                            break
                elif event.key == pygame.K_p:
                    paused = not paused
                elif event.key == pygame.K_m:
                    muted = not muted
                    volume = 0 if muted else 1
                    if music_available:
                        pygame.mixer.music.set_volume(volume)
            elif event.type == pygame.MOUSEBUTTONDOWN and paused:
                main_menu_btn = pygame.Rect(WINDOW_WIDTH//2-75, WINDOW_HEIGHT//2+40, 150, 50)
                if main_menu_btn.collidepoint(event.pos):
                    main_menu()
                    return

        if not paused and fall_time > fall_speed:
            fall_time = 0
            current_piece.move(0, 1)
            if not g.valid_position(current_piece, grid):
                current_piece.move(0, -1)
                rows_before = [i for i, row in enumerate(grid) if None not in row]
                process_lock(rows_before)

        draw_window_game()

    # --- Game Over Screen ---
    restart_btn = pygame.Rect(WINDOW_WIDTH//2-75, WINDOW_HEIGHT//2+40, 150, 50)
    while True:
        screen.fill(BG_COLOR)
        utils.draw_text_center(screen, f"GAME OVER!", font, (255,0,0),
                               WINDOW_WIDTH//2, WINDOW_HEIGHT//2-20)
        utils.draw_text_center(screen, f"Score: {score}", font, TEXT_COLOR,
                               WINDOW_WIDTH//2, WINDOW_HEIGHT//2+10)
        utils.draw_text_center(screen, f"Level: {level} | Keys: {keys_total}", font, TEXT_COLOR,
                               WINDOW_WIDTH//2, WINDOW_HEIGHT//2+40)
        draw_button(restart_btn, "Restart", restart_btn.collidepoint(pygame.mouse.get_pos()))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if restart_btn.collidepoint(event.pos):
                    play_game()
                    return

# --- Run Game ---
if __name__ == "__main__":
    main_menu()
    # Ensure the program waits before closing
    pygame.quit()
    input("Press Enter to exit...")
