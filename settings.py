# settings.py
import pygame

# --- Cấu hình Màn hình & Grid ---
TILE_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SIDEBAR_WIDTH = 250
SCREEN_WIDTH = GRID_WIDTH * TILE_SIZE + SIDEBAR_WIDTH
SCREEN_HEIGHT = GRID_HEIGHT * TILE_SIZE
FPS = 60

# --- Màu sắc (R, G, B) ---
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
DARK_GRAY = (50, 50, 50)
RED = (200, 50, 50)
BLUE = (50, 50, 200)
GREEN = (50, 200, 50)
YELLOW = (255, 215, 0)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
BG_COLOR = (20, 20, 30)
GRID_COLOR = (40, 40, 50)
BUTTON_COLOR = (70, 70, 90)
BUTTON_HOVER_COLOR = (100, 100, 130)

# --- Cấu hình Game Logic ---
MIN_WORD_LENGTH = 3
DEFAULT_FALL_SPEED = 500  # ms
FAST_DROP_SPEED = 20      

# --- Cấu hình Hiệu Ứng ---
ANIMATION_DURATION = 1200 
ACHIEVEMENT_DURATION = 3000

# --- Cấu hình Mặc Định (Cho tính năng Reset) ---
DEFAULT_MUSIC_VOL = 50
DEFAULT_SFX_VOL = 50
DEFAULT_GAME_SPEED = 500
DEFAULT_FULLSCREEN = False



# --- Trọng số Chữ cái ---
ALPHABET_WEIGHTS = {
    'A': 9, 'B': 2, 'C': 2, 'D': 4, 'E': 12, 'F': 2, 'G': 3, 'H': 2, 
    'I': 9, 'J': 1, 'K': 1, 'L': 4, 'M': 2, 'N': 6, 'O': 8, 'P': 2, 
    'Q': 1, 'R': 6, 'S': 4, 'T': 6, 'U': 4, 'V': 2, 'W': 2, 'X': 1, 
    'Y': 2, 'Z': 1
}

LETTER_POOL = []
for char, weight in ALPHABET_WEIGHTS.items():
    LETTER_POOL.extend([char] * weight)

SHAPES = {
    'T': [(0, 0), (-1, 0), (1, 0), (0, -1)],
    'O': [(0, 0), (0, -1), (1, 0), (1, -1)],
    'I': [(0, 0), (-1, 0), (1, 0), (2, 0)],
    'L': [(0, 0), (-1, 0), (1, 0), (1, -1)],
    'J': [(0, 0), (-1, 0), (1, 0), (-1, -1)],
    'S': [(0, 0), (-1, 0), (0, -1), (1, -1)],
    'Z': [(0, 0), (1, 0), (0, -1), (-1, -1)]
}