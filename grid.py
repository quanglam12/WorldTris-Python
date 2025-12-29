# grid.py
import pygame
import random
from settings import *

class Grid:
    def __init__(self, dictionary_manager):
        self.width = GRID_WIDTH
        self.height = GRID_HEIGHT
        self.grid = [[None for _ in range(self.width)] for _ in range(self.height)]
        self.dict_manager = dictionary_manager
        
        self.highlight_cells = [] 
        self.animation_timer = 0

    def is_inside(self, x, y):
        return 0 <= x < self.width and y < self.height

    def add_tetromino(self, tetromino):
        for block in tetromino.blocks:
            if block.y >= 0 and block.x >= 0 and block.x < self.width and block.y < self.height:
                self.grid[block.y][block.x] = block

    def check_collision(self, tetromino, dx=0, dy=0):
        for idx, (bx, by) in enumerate(tetromino.shape_coords):
            nx = tetromino.x + bx + dx
            ny = tetromino.y + by + dy
            if nx < 0 or nx >= self.width: return True
            if ny >= self.height: return True
            if ny >= 0 and self.grid[ny][nx] is not None: return True
        return False

    def scan_grid_for_words(self, discovered_words_set):
        cells_to_remove = set()
        temp_found_words = [] 

        # 1. Quét hàng ngang
        for y in range(self.height):
            row_blocks = self.grid[y]
            row_str = "".join([b.letter if b else ' ' for b in row_blocks])
            segments = self._get_segments_with_indices(row_str)
            for segment_str, start_index in segments:
                found = self._find_words_in_string(segment_str)
                for word in found:
                    temp_found_words.append(word)
                    idx_in_segment = segment_str.find(word)
                    real_x = start_index + idx_in_segment
                    for k in range(len(word)):
                        cells_to_remove.add((real_x + k, y))

        # 2. Quét cột dọc
        for x in range(self.width):
            col_blocks = [self.grid[y][x] for y in range(self.height)]
            col_str = "".join([b.letter if b else ' ' for b in col_blocks])
            segments = self._get_segments_with_indices(col_str)
            for segment_str, start_index in segments:
                found = self._find_words_in_string(segment_str)
                for word in found:
                    temp_found_words.append(word)
                    idx_in_segment = segment_str.find(word)
                    real_y = start_index + idx_in_segment
                    for k in range(len(word)):
                        cells_to_remove.add((x, real_y + k))
        
        # 3. Quét hàng đầy
        lines_cleared = []
        for y in range(self.height):
            if all(self.grid[y][x] is not None for x in range(self.width)):
                lines_cleared.append(y)
                for x in range(self.width):
                    cells_to_remove.add((x, y))

        return {
            'cells': list(cells_to_remove),
            'words': temp_found_words,
            'lines': len(lines_cleared)
        }

    def remove_cells_and_apply_gravity(self, cells_to_remove):
        """Logic Shift Gravity"""
        cells_set = set(cells_to_remove)
        for x in range(self.width):
            drop_amount = 0
            for y in range(self.height - 1, -1, -1):
                if (x, y) in cells_set:
                    self.grid[y][x] = None
                    drop_amount += 1
                elif drop_amount > 0 and self.grid[y][x] is not None:
                    new_y = y + drop_amount
                    self.grid[new_y][x] = self.grid[y][x]
                    self.grid[new_y][x].y = new_y
                    self.grid[y][x] = None

    def _get_segments_with_indices(self, line_str):
        segments = []
        current_word = ""
        start_idx = -1
        for i, char in enumerate(line_str):
            if char != ' ':
                if current_word == "": start_idx = i
                current_word += char
            else:
                if len(current_word) >= MIN_WORD_LENGTH:
                    segments.append((current_word, start_idx))
                current_word = ""
        if len(current_word) >= MIN_WORD_LENGTH:
            segments.append((current_word, start_idx))
        return segments

    def _find_words_in_string(self, text):
        found = []
        length = len(text)
        if self.dict_manager.is_valid_word(text): return [text]
        for l in range(length, MIN_WORD_LENGTH - 1, -1):
            for i in range(length - l + 1):
                sub = text[i : i+l]
                if self.dict_manager.is_valid_word(sub):
                    found.append(sub)
                    return found 
        return found

    def draw(self, surface, is_animating=False):
        for x in range(self.width):
            for y in range(self.height):
                rect = pygame.Rect(x*TILE_SIZE, y*TILE_SIZE, TILE_SIZE, TILE_SIZE)
                pygame.draw.rect(surface, GRID_COLOR, rect, 1)
                
                block = self.grid[y][x]
                if block:
                    # --- NÂNG CẤP HIỆU ỨNG ---
                    if is_animating and (x, y) in self.highlight_cells:
                        # Nhấp nháy nhanh hơn và nhiều màu hơn (Disco Effect)
                        tick = pygame.time.get_ticks()
                        if (tick // 100) % 3 == 0:
                            highlight_color = YELLOW
                        elif (tick // 100) % 3 == 1:
                            highlight_color = RED
                        else:
                            highlight_color = WHITE
                        
                        block.draw_highlight(surface, highlight_color)
                        
                        # Vẽ thêm viền đậm nổi bật
                        glow_rect = rect.inflate(4, 4)
                        pygame.draw.rect(surface, highlight_color, glow_rect, 3)
                    else:
                        block.draw(surface)