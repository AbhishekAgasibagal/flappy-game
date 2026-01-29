import pygame
import os
import sys

# 1. AUDIO & ENGINE SETUP
pygame.mixer.pre_init(44100, -16, 2, 1024)
pygame.init()
pygame.mixer.init()

# Screen Dimensions
WIDTH, HEIGHT = 500, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Final Polish: Score & Win Edition")
clock = pygame.time.Clock()

# Fonts
font = pygame.font.SysFont("Arial", 40, bold=True)
death_font = pygame.font.SysFont("Arial", 50, bold=True)
win_font = pygame.font.SysFont("Arial", 65, bold=True)

# 2. PATHS & ASSETS
BASE_PATH = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_PATH, 'assets', 'images')
SND_DIR = os.path.join(BASE_PATH, 'assets', 'sounds')

def load_assets():
    bg_path = os.path.join(IMG_DIR, 'backgroundd.png')
    if not os.path.exists(bg_path): bg_path = os.path.join(IMG_DIR, 'background.png')
    bg = pygame.transform.scale(pygame.image.load(bg_path), (WIDTH, HEIGHT))
    # Forced square scale 65x65 for perfect circular hitbox
    bird = pygame.transform.scale(pygame.image.load(os.path.join(IMG_DIR, 'bird.png')), (65, 65))
    pipe = pygame.image.load(os.path.join(IMG_DIR, 'pipe.png'))
    return bg, bird, pipe

BG_IMG, BIRD_IMG, PIPE_IMG = load_assets()

# 3. SOUND SETUP
def play_music():
    path = os.path.join(SND_DIR, 'bg-music.mp3')
    if os.path.exists(path):
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.play(-1)
        except: print("Error loading bg-music.mp3. Try converting to WAV.")

# Sound Effects
def get_sound(filename):
    path = os.path.join(SND_DIR, filename)
    if os.path.exists(path):
        try: return pygame.mixer.Sound(path)
        except: print(f"Error loading {filename}. Try converting to WAV.")
    return None

HIT_SOUND = get_sound('hit.mp3')
WIN_SOUND = get_sound('win.mp3')

play_music()

# 4. GAME VARIABLES
gravity = 0.25
bird_movement = 0
game_active = True
game_won = False
score = 0
bird_rect = BIRD_IMG.get_rect(center=(100, HEIGHT // 2))

# PIPE CONFIGURATION (Perfect Rectangles)
PIPE_GAP = 200      
PIPE_HEIGHT = 300   
pipe_list = []
SPAWNPIPE = pygame.USEREVENT
pygame.time.set_timer(SPAWNPIPE, 1500)

# 5. FUNCTIONS
def create_pipe():
    pipe_width = 80
    # Bottom Pipe (Anchored to floor)
    bottom_surf = pygame.transform.scale(PIPE_IMG, (pipe_width, PIPE_HEIGHT))
    bottom_rect = bottom_surf.get_rect(midbottom=(500, HEIGHT))
    # Top Pipe (Anchored to ceiling)
    top_pipe_h = HEIGHT - PIPE_HEIGHT - PIPE_GAP
    top_surf = pygame.transform.flip(pygame.transform.scale(PIPE_IMG, (pipe_width, top_pipe_h)), False, True)
    top_rect = top_surf.get_rect(midtop=(500, 0))
    return [bottom_rect, bottom_surf, True], [top_rect, top_surf, True]

def check_collision(pipes, bird_surf, bird_rect):
    bird_mask = pygame.mask.from_surface(bird_surf)
    for pipe_pair in pipes:
        for p_rect, p_surf, _ in pipe_pair:
            p_mask = pygame.mask.from_surface(p_surf)
            offset = (p_rect.x - bird_rect.x, p_rect.y - bird_rect.y)
            if bird_mask.overlap(p_mask, offset):
                if HIT_SOUND: HIT_SOUND.play()
                pygame.mixer.music.stop()
                return False
    if bird_rect.top <= -50 or bird_rect.bottom >= HEIGHT:
        if HIT_SOUND: HIT_SOUND.play()
        pygame.mixer.music.stop()
        return False
    return True

def draw_score(current_score):
    score_surf = font.render(str(int(current_score)), True, (255, 255, 255))
    score_rect = score_surf.get_rect(center=(WIDTH // 2, 100))
    screen.blit(score_surf, score_rect)

# 6. MAIN LOOP
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            if game_active and not game_won:
                bird_movement = 0
                bird_movement -= 8
            else:
                # Reset
                game_active = True
                game_won = False
                pipe_list.clear()
                bird_rect.center = (100, HEIGHT // 2)
                bird_movement = 0
                score = 0
                play_music()
        
        if event.type == SPAWNPIPE and game_active and not game_won:
            pipe_list.append(create_pipe())

    screen.blit(BG_IMG, (0, 0))

    if game_active and not game_won:
        # Bird
        bird_movement += gravity
        rotated_bird = pygame.transform.rotozoom(BIRD_IMG, -bird_movement * 3, 1)
        bird_rect = rotated_bird.get_rect(center=bird_rect.center)
        bird_rect.centery += bird_movement
        
        # Pipes & Scoring logic
        for pipe_pair in pipe_list:
            pipe_pair[0][0].centerx -= 5
            pipe_pair[1][0].centerx -= 5
            # Scoring check
            if pipe_pair[0][0].right < bird_rect.left and pipe_pair[0][2]:
                score += 1
                pipe_pair[0][2] = False
                if score == 7:
                    game_won = True
                    pygame.mixer.music.stop()
                    if WIN_SOUND: WIN_SOUND.play()
        
        pipe_list = [p for p in pipe_list if p[0][0].right > -50]

        for p in pipe_list:
            screen.blit(p[0][1], p[0][0]) 
            screen.blit(p[1][1], p[1][0]) 
        
        screen.blit(rotated_bird, bird_rect)
        draw_score(score)
        game_active = check_collision(pipe_list, rotated_bird, bird_rect)

    elif game_won:
        win_msg = win_font.render("YOU WIN!", True, (0, 255, 100))
        retry = font.render("Space to Play Again", True, (255, 255, 255))
        screen.blit(win_msg, (WIDTH // 2 - win_msg.get_width() // 2, HEIGHT // 2 - 60))
        screen.blit(retry, (WIDTH // 2 - retry.get_width() // 2, HEIGHT // 2 + 40))
        draw_score(score)
    else:
        msg = death_font.render("penguin ke mkb", True, (57, 255, 20 ))
        retry = font.render("Press Space to Restart", True, (255, 255, 255))
        screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2 - 50))
        screen.blit(retry, (WIDTH // 2 - retry.get_width() // 2, HEIGHT // 2 + 50))
        draw_score(score)

    pygame.display.update()
    clock.tick(60)