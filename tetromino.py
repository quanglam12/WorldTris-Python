# tetromino.py
import pygame
import random
from settings import *

class Block:
    """Đại diện cho một ô vuông nhỏ chứa một chữ cái."""
    def __init__(self, x, y, letter, color=WHITE):
        self.x = x  # Tọa độ Grid (cột)
        self.y = y  # Tọa độ Grid (hàng)
        self.letter = letter
        self.color = color
        self.font = pygame.font.SysFont('Arial', TILE_SIZE - 5, bold=True)

    def draw(self, surface, offset_x=0, offset_y=0):
        # Vẽ dựa trên tọa độ Grid (self.x, self.y)
        rect = pygame.Rect(
            self.x * TILE_SIZE + offset_x, 
            self.y * TILE_SIZE + offset_y, 
            TILE_SIZE - 1, TILE_SIZE - 1
        )
        pygame.draw.rect(surface, BLUE, rect)
        pygame.draw.rect(surface, WHITE, rect, 1)
        
        text_surf = self.font.render(self.letter, True, self.color)
        text_rect = text_surf.get_rect(center=rect.center)
        surface.blit(text_surf, text_rect)
        
    def draw_at(self, surface, pixel_x, pixel_y):
        """Hàm vẽ block tại tọa độ pixel cụ thể (dùng cho Preview)"""
        rect = pygame.Rect(pixel_x, pixel_y, TILE_SIZE - 1, TILE_SIZE - 1)
        pygame.draw.rect(surface, BLUE, rect)
        pygame.draw.rect(surface, WHITE, rect, 1)
        
        text_surf = self.font.render(self.letter, True, self.color)
        text_rect = text_surf.get_rect(center=rect.center)
        surface.blit(text_surf, text_rect)

    def draw_highlight(self, surface, color):
        """Hàm vẽ block với màu highlight (dùng cho hiệu ứng nổ từ)"""
        rect = pygame.Rect(
            self.x * TILE_SIZE, 
            self.y * TILE_SIZE, 
            TILE_SIZE - 1, TILE_SIZE - 1
        )
        pygame.draw.rect(surface, color, rect) # Vẽ nền màu highlight (Vàng)
        pygame.draw.rect(surface, WHITE, rect, 1)
        
        # Đổi màu chữ sang ĐEN cho dễ nhìn trên nền sáng
        text_surf = self.font.render(self.letter, True, BLACK)
        text_rect = text_surf.get_rect(center=rect.center)
        surface.blit(text_surf, text_rect)

class Tetromino:
    """Đại diện cho khối gạch đang rơi (gồm 4 Block)."""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.shape_type = random.choice(list(SHAPES.keys()))
        self.shape_coords = SHAPES[self.shape_type]
        self.blocks = []
        
        # --- THUẬT TOÁN SMART GENERATION ---
        letters = [random.choice(LETTER_POOL) for _ in range(4)]
        
        # Heuristic 1: Đảm bảo nguyên âm
        vowels = ['A', 'E', 'I', 'O', 'U', 'Y']
        has_vowel = any(l in vowels for l in letters)
        if not has_vowel:
            replace_index = random.randint(0, 3)
            letters[replace_index] = random.choice(['A', 'E', 'I', 'O', 'U'])

        # Heuristic 2: Hạn chế chữ khó
        hard_letters = ['J', 'K', 'Q', 'X', 'Z']
        hard_count = sum(1 for l in letters if l in hard_letters)
        if hard_count > 1:
            common_backups = ['E', 'A', 'R', 'T', 'N', 'S']
            replaced_count = 0
            for i in range(4):
                if letters[i] in hard_letters:
                    if replaced_count < hard_count - 1:
                        letters[i] = random.choice(common_backups)
                        replaced_count += 1
        
        for i in range(4):
            self.blocks.append(Block(0, 0, letters[i]))
            
        self.update_blocks_position()

    def update_blocks_position(self):
        for i, (dx, dy) in enumerate(self.shape_coords):
            self.blocks[i].x = self.x + dx
            self.blocks[i].y = self.y + dy

    def move(self, dx, dy):
        self.x += dx
        self.y += dy
        self.update_blocks_position()

    def rotate(self):
        if self.shape_type == 'O': return
        new_coords = []
        for x, y in self.shape_coords:
            new_coords.append((-y, x))
        self.shape_coords = new_coords
        self.update_blocks_position()

    def draw(self, surface):
        for block in self.blocks:
            block.draw(surface)

    def draw_preview(self, surface, x_pos, y_pos):
        for i, (dx, dy) in enumerate(self.shape_coords):
            px = x_pos + dx * TILE_SIZE
            py = y_pos + dy * TILE_SIZE
            self.blocks[i].draw_at(surface, px, py)