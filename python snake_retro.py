import pygame
import random
import sys
import time

# Init
pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)

# Constants
WIDTH, HEIGHT = 800, 600
GRID_SIZE = 20
GRID_W = WIDTH // GRID_SIZE
GRID_H = HEIGHT // GRID_SIZE
FPS = 10

# Retro CRT color palette
BLACK      = (0, 0, 0)
GREEN      = (0, 255, 70)
DARK_GREEN = (0, 100, 30)
BRIGHT_GREEN = (180, 255, 180)
RED        = (255, 50, 50)
YELLOW     = (255, 220, 0)
CYAN       = (0, 220, 255)
GRAY       = (40, 40, 40)
DIM_GREEN  = (0, 60, 20)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SNAKE v1.0 — RETRO EDITION")
clock = pygame.time.Clock()

# Fonts
try:
    font_big   = pygame.font.SysFont("Courier New", 52, bold=True)
    font_med   = pygame.font.SysFont("Courier New", 28, bold=True)
    font_small = pygame.font.SysFont("Courier New", 18)
except:
    font_big   = pygame.font.SysFont("monospace", 52, bold=True)
    font_med   = pygame.font.SysFont("monospace", 28, bold=True)
    font_small = pygame.font.SysFont("monospace", 18)

# Beep sounds via pygame synth
def make_beep(freq=440, duration=50, volume=0.3):
    sample_rate = 22050
    n_samples = int(sample_rate * duration / 1000)
    buf = bytearray(n_samples)
    for i in range(n_samples):
        val = int(127 + 127 * __import__('math').sin(2 * __import__('math').pi * freq * i / sample_rate))
        buf[i] = val
    sound = pygame.mixer.Sound(buffer=bytes(buf))
    sound.set_volume(volume)
    return sound

eat_sound  = make_beep(880, 60, 0.4)
die_sound  = make_beep(110, 300, 0.5)
move_sound = make_beep(220, 20, 0.1)

# CRT scanline surface
scanlines = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
for y in range(0, HEIGHT, 2):
    pygame.draw.line(scanlines, (0, 0, 0, 60), (0, y), (WIDTH, y))

# Glow effect helper
def draw_text_glow(surface, text, font, color, glow_color, x, y, center=True):
    for dx, dy in [(-2,0),(2,0),(0,-2),(0,2),(-1,-1),(1,1),(-1,1),(1,-1)]:
        glow = font.render(text, True, glow_color)
        r = glow.get_rect()
        if center:
            r.center = (x + dx, y + dy)
        else:
            r.topleft = (x + dx, y + dy)
        surface.blit(glow, r)
    main = font.render(text, True, color)
    r = main.get_rect()
    if center:
        r.center = (x, y)
    else:
        r.topleft = (x, y)
    surface.blit(main, r)

def draw_grid():
    for x in range(0, WIDTH, GRID_SIZE):
        pygame.draw.line(screen, DIM_GREEN, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, GRID_SIZE):
        pygame.draw.line(screen, DIM_GREEN, (0, y), (WIDTH, y))

def draw_border():
    pygame.draw.rect(screen, GREEN, (0, 0, WIDTH, HEIGHT), 3)
    pygame.draw.rect(screen, DARK_GREEN, (3, 3, WIDTH-6, HEIGHT-6), 1)

def place_food(snake):
    while True:
        pos = (random.randint(1, GRID_W-2), random.randint(3, GRID_H-2))
        if pos not in snake:
            return pos

def draw_snake(snake):
    for i, (x, y) in enumerate(snake):
        rx, ry = x * GRID_SIZE, y * GRID_SIZE
        if i == 0:
            # Head — brighter
            pygame.draw.rect(screen, BRIGHT_GREEN, (rx+1, ry+1, GRID_SIZE-2, GRID_SIZE-2))
            pygame.draw.rect(screen, GREEN, (rx+3, ry+3, GRID_SIZE-6, GRID_SIZE-6))
        else:
            alpha = max(80, 255 - i * 8)
            col = (0, min(255, alpha), int(alpha * 0.3))
            pygame.draw.rect(screen, col, (rx+2, ry+2, GRID_SIZE-4, GRID_SIZE-4))
            pygame.draw.rect(screen, DARK_GREEN, (rx+2, ry+2, GRID_SIZE-4, GRID_SIZE-4), 1)

def draw_food(food, tick):
    x, y = food
    rx, ry = x * GRID_SIZE, y * GRID_SIZE
    pulse = abs((tick % 20) - 10) / 10.0
    size = int(4 + 4 * pulse)
    cx, cy = rx + GRID_SIZE // 2, ry + GRID_SIZE // 2
    pygame.draw.circle(screen, RED, (cx, cy), size + 3)
    pygame.draw.circle(screen, YELLOW, (cx, cy), size)

def draw_hud(score, high_score, level):
    # Top bar background
    pygame.draw.rect(screen, GRAY, (0, 0, WIDTH, GRID_SIZE * 2))
    pygame.draw.line(screen, GREEN, (0, GRID_SIZE*2), (WIDTH, GRID_SIZE*2), 2)

    draw_text_glow(screen, f"SCORE: {score:06d}", font_small, GREEN, DARK_GREEN,
                   10, GRID_SIZE, center=False)
    draw_text_glow(screen, f"HIGH: {high_score:06d}", font_small, CYAN, (0,80,100),
                   WIDTH//2 - 60, GRID_SIZE, center=False)
    draw_text_glow(screen, f"LVL: {level}", font_small, YELLOW, (80,60,0),
                   WIDTH - 90, GRID_SIZE, center=False)

def title_screen(high_score):
    t = 0
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()

        screen.fill(BLACK)
        draw_grid()
        draw_border()

        blink = (t // 15) % 2 == 0

        draw_text_glow(screen, ">> SNAKE <<", font_big, GREEN, DARK_GREEN, WIDTH//2, 160)
        draw_text_glow(screen, "RETRO EDITION", font_small, CYAN, (0,60,80), WIDTH//2, 225)

        draw_text_glow(screen, f"HIGH SCORE: {high_score:06d}", font_med, YELLOW, (80,60,0), WIDTH//2, 310)

        if blink:
            draw_text_glow(screen, "[ PRESS ENTER TO START ]", font_small, GREEN, DARK_GREEN, WIDTH//2, 400)

        draw_text_glow(screen, "USE ARROW KEYS OR WASD", font_small, GRAY, BLACK, WIDTH//2, 460)
        draw_text_glow(screen, "ESC = QUIT", font_small, GRAY, BLACK, WIDTH//2, 490)

        # Animated snake demo
        demo_len = 8
        offset = (t // 4) % (GRID_W - 2)
        for i in range(demo_len):
            sx = (2 + offset - i) % (GRID_W - 2) + 1
            sy = GRID_H - 3
            col = (0, max(40, 200 - i * 20), 40)
            pygame.draw.rect(screen, col, (sx*GRID_SIZE+2, sy*GRID_SIZE+2, GRID_SIZE-4, GRID_SIZE-4))

        screen.blit(scanlines, (0, 0))
        pygame.display.flip()
        clock.tick(30)
        t += 1

def game_over_screen(score, high_score):
    t = 0
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_r):
                    return True
                if event.key == pygame.K_ESCAPE:
                    return False

        screen.fill(BLACK)
        draw_grid()
        draw_border()

        flash = (t // 8) % 2 == 0
        col = RED if flash else YELLOW

        draw_text_glow(screen, "GAME OVER", font_big, col, (80,0,0), WIDTH//2, 200)
        draw_text_glow(screen, f"SCORE: {score:06d}", font_med, GREEN, DARK_GREEN, WIDTH//2, 290)

        if score >= high_score and score > 0:
            draw_text_glow(screen, "** NEW HIGH SCORE! **", font_med, YELLOW, (80,60,0), WIDTH//2, 340)

        draw_text_glow(screen, "[ R / ENTER ] RETRY    [ ESC ] QUIT", font_small, CYAN, (0,60,80), WIDTH//2, 420)

        screen.blit(scanlines, (0, 0))
        pygame.display.flip()
        clock.tick(30)
        t += 1

def run_game(high_score):
    snake = [(GRID_W//2, GRID_H//2), (GRID_W//2-1, GRID_H//2), (GRID_W//2-2, GRID_H//2)]
    direction = (1, 0)
    next_dir = direction
    food = place_food(snake)
    score = 0
    level = 1
    tick = 0
    speed = FPS

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
                    next_dir = (0, -1)
                elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
                    next_dir = (0, 1)
                elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
                    next_dir = (-1, 0)
                elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
                    next_dir = (1, 0)
                elif event.key == pygame.K_ESCAPE:
                    return score, high_score

        direction = next_dir
        head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

        # Wall collision
        if head[0] <= 0 or head[0] >= GRID_W-1 or head[1] <= 2 or head[1] >= GRID_H-1:
            die_sound.play()
            time.sleep(0.4)
            return score, max(score, high_score)

        # Self collision
        if head in snake:
            die_sound.play()
            time.sleep(0.4)
            return score, max(score, high_score)

        snake.insert(0, head)

        if head == food:
            eat_sound.play()
            score += 10 * level
            food = place_food(snake)
            # Level up every 5 foods
            if (len(snake) - 3) % 5 == 0 and len(snake) > 3:
                level += 1
                speed = min(FPS + level * 2, 25)
        else:
            snake.pop()

        # Draw
        screen.fill(BLACK)
        draw_grid()
        draw_snake(snake)
        draw_food(food, tick)
        draw_hud(score, high(score, high_score), level)
        draw_border()
        screen.blit(scanlines, (0, 0))
        pygame.display.flip()
        clock.tick(speed)
        tick += 1

def high(score, hs):
    return max(score, hs)

def main():
    high_score = 0
    title_screen(high_score)

    while True:
        score, high_score = run_game(high_score)
        play_again = game_over_screen(score, high_score)
        if not play_again:
            break
        title_screen(high_score)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
