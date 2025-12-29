# ui.py
import pygame
from settings import *

# --- UI COMPONENTS ---
class Button:
    def __init__(self, x, y, width, height, text, font, bg_color=BUTTON_COLOR, hover_color=BUTTON_HOVER_COLOR):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.current_color = bg_color

    def draw(self, surface, mouse_pos):
        """Cập nhật: Nhận mouse_pos từ ngoài vào để xử lý hover đúng tỉ lệ"""
        if self.rect.collidepoint(mouse_pos):
            self.current_color = self.hover_color
        else:
            self.current_color = self.bg_color
        
        pygame.draw.rect(surface, self.current_color, self.rect, border_radius=8)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=8)
        
        text_surf = self.font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def is_clicked(self, event):
        # Event đã được scale ở main.py trước khi truyền vào đây nên dùng trực tiếp
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

class Slider:
    def __init__(self, x, y, width, height, min_val, max_val, initial_val):
        self.rect = pygame.Rect(x, y, width, height)
        self.min_val = min_val
        self.max_val = max_val
        self.val = initial_val
        self.knob_rect = pygame.Rect(x, y - 5, 10, height + 10)
        self.dragging = False
        self.update_knob_position()

    def update_knob_position(self):
        ratio = (self.val - self.min_val) / (self.max_val - self.min_val)
        self.knob_rect.centerx = self.rect.x + self.rect.width * ratio

    def draw(self, surface):
        pygame.draw.rect(surface, GRAY, self.rect, border_radius=5)
        pygame.draw.rect(surface, GREEN, self.knob_rect, border_radius=5)

    def handle_event(self, event, mouse_pos):
        """Cập nhật: Cần mouse_pos đã scale để kéo thả chính xác"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.knob_rect.collidepoint(event.pos) or self.rect.collidepoint(event.pos):
                self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        
        # Logic kéo thả dùng mouse_pos đã scale
        if self.dragging and pygame.mouse.get_pressed()[0]:
            mouse_x = mouse_pos[0] # Sử dụng tọa độ x đã được scale
            mouse_x = max(self.rect.x, min(mouse_x, self.rect.right))
            ratio = (mouse_x - self.rect.x) / self.rect.width
            self.val = self.min_val + ratio * (self.max_val - self.min_val)
            self.update_knob_position()
            return True
        return False

class InputBox:
    def __init__(self, x, y, w, h, font):
        self.rect = pygame.Rect(x, y, w, h)
        self.color = GRAY
        self.text = ''
        self.font = font
        self.active = False

    def handle_event(self, event):
        # Event đã được scale ở main.py
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.active = not self.active
            else:
                self.active = False
            self.color = WHITE if self.active else GRAY
        if event.type == pygame.KEYDOWN:
            if self.active:
                if event.key == pygame.K_RETURN:
                    return self.text 
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                else:
                    if len(self.text) < 15: 
                        self.text += event.unicode
        return None

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, 2)
        txt_surface = self.font.render(self.text, True, WHITE)
        surface.blit(txt_surface, (self.rect.x+5, self.rect.y+5))
        self.rect.w = max(100, txt_surface.get_width()+10)

# --- MAIN UI CLASS ---
class UI:
    def __init__(self, surface):
        self.surface = surface
        self.font = pygame.font.SysFont('Arial', 18)
        self.big_font = pygame.font.SysFont('Arial', 30, bold=True)
        self.title_font = pygame.font.SysFont('Arial', 40, bold=True)
        self.achieve_font = pygame.font.SysFont('Arial', 20, bold=True)
        self.desc_font = pygame.font.SysFont('Arial', 16)
        
        self.mouse_pos = (0, 0) # Lưu tọa độ chuột ảo

        # Menu Buttons
        cx = SCREEN_WIDTH // 2 - 100
        cy = 100
        gap = 50
        self.btn_play = Button(cx, cy, 200, 40, "PLAY", self.big_font, GREEN)
        self.btn_load = Button(cx, cy + gap, 200, 40, "LOAD GAME", self.big_font)
        self.btn_tutorial = Button(cx, cy + gap*2, 200, 40, "TUTORIAL", self.big_font)
        self.btn_settings = Button(cx, cy + gap*3, 200, 40, "SETTINGS", self.big_font)
        self.btn_unlocked = Button(cx, cy + gap*4, 200, 40, "MY WORDS", self.big_font, (100, 100, 200))
        self.btn_achievements = Button(cx, cy + gap*5, 200, 40, "TROPHIES", self.big_font, PURPLE)
        self.btn_dict = Button(cx, cy + gap*6, 200, 40, "DICTIONARY", self.big_font)
        self.btn_quit = Button(cx, cy + gap*7, 200, 40, "EXIT", self.big_font, RED)

        # In-game Buttons
        self.btn_menu_ingame = Button(SCREEN_WIDTH - 120, SCREEN_HEIGHT - 60, 100, 40, "MENU", self.font, DARK_GRAY)

        # In-game Overlay Buttons
        ox = SCREEN_WIDTH // 2 - 90
        oy = 130 
        self.btn_resume = Button(ox, oy, 180, 40, "RESUME", self.font, GREEN)
        self.btn_save = Button(ox, oy + 50, 180, 40, "SAVE GAME", self.font)
        self.btn_setting_sub = Button(ox, oy + 100, 180, 40, "SETTINGS", self.font)
        self.btn_unlocked_sub = Button(ox, oy + 150, 180, 40, "MY WORDS", self.font, (100, 100, 200))
        self.btn_achievements_sub = Button(ox, oy + 200, 180, 40, "TROPHIES", self.font, PURPLE)
        self.btn_dict_sub = Button(ox, oy + 250, 180, 40, "DICTIONARY", self.font)
        self.btn_quit_main = Button(ox, oy + 300, 180, 40, "QUIT TO MAIN", self.font, RED)
        
        # Game Over Buttons
        gox = SCREEN_WIDTH // 2 - 100
        goy = SCREEN_HEIGHT // 2 + 50
        self.btn_gameover_restart = Button(gox, goy, 200, 40, "PLAY AGAIN", self.big_font, GREEN)
        self.btn_gameover_unlocked = Button(gox, goy + 50, 200, 40, "MY WORDS", self.big_font, (100, 100, 200))
        self.btn_gameover_achievements = Button(gox, goy + 100, 200, 40, "TROPHIES", self.big_font, PURPLE)
        self.btn_gameover_menu = Button(gox, goy + 150, 200, 40, "MAIN MENU", self.big_font, RED)

        # Common Buttons
        self.btn_back = Button(20, SCREEN_HEIGHT - 60, 100, 40, "BACK", self.font, RED)
        self.input_dict = InputBox(SCREEN_WIDTH//2 - 100, 80, 140, 32, self.font)
        self.btn_add_word = Button(SCREEN_WIDTH//2 + 60, 80, 60, 32, "ADD", self.font, BLUE)

        # Settings Buttons
        self.btn_fullscreen = Button(SCREEN_WIDTH//2 + 40, 340, 80, 30, "OFF", self.font, DARK_GRAY)
        self.btn_reset_defaults = Button(SCREEN_WIDTH - 170, SCREEN_HEIGHT - 60, 150, 40, "RESET DEFAULT", self.font, ORANGE)

        # Music Controls
        self.btn_prev_music = Button(SCREEN_WIDTH//2 - 120, 450, 40, 40, "<", self.big_font)
        self.btn_next_music = Button(SCREEN_WIDTH//2 + 80, 450, 40, 40, ">", self.big_font)
        self.btn_music_mode = Button(SCREEN_WIDTH//2 - 60, 500, 120, 40, "MODE", self.font, DARK_GRAY)

    def update_mouse(self, pos):
        """Cập nhật tọa độ chuột ảo từ main loop"""
        self.mouse_pos = pos

    def draw_main_menu(self):
        self.surface.fill(BG_COLOR)
        title = self.title_font.render("WORDTRIS", True, YELLOW)
        self.surface.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 30))
        
        # Truyền self.mouse_pos vào draw của button
        self.btn_play.draw(self.surface, self.mouse_pos)
        self.btn_load.draw(self.surface, self.mouse_pos)
        self.btn_tutorial.draw(self.surface, self.mouse_pos)
        self.btn_settings.draw(self.surface, self.mouse_pos)
        self.btn_unlocked.draw(self.surface, self.mouse_pos)
        self.btn_achievements.draw(self.surface, self.mouse_pos)
        self.btn_dict.draw(self.surface, self.mouse_pos)
        self.btn_quit.draw(self.surface, self.mouse_pos)

    def draw_settings_screen(self, music_slider, sfx_slider, speed_slider, current_track_name, mode_text, is_fullscreen):
        self.surface.fill(BG_COLOR)
        title = self.title_font.render("SETTINGS", True, WHITE)
        self.surface.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 30))

        labels = ["Music Volume", "SFX Volume", "Game Speed"]
        sliders = [music_slider, sfx_slider, speed_slider]
        
        start_y = 100
        gap = 80
        for i, (txt, slider) in enumerate(zip(labels, sliders)):
            lbl = self.font.render(txt, True, WHITE)
            self.surface.blit(lbl, (SCREEN_WIDTH//2 - 100, start_y + i*gap - 30))
            slider.draw(self.surface)
            val_txt = self.font.render(f"{int(slider.val)}", True, YELLOW)
            self.surface.blit(val_txt, (slider.rect.right + 20, slider.rect.y))

        fs_lbl = self.font.render("Fullscreen:", True, WHITE)
        self.surface.blit(fs_lbl, (SCREEN_WIDTH//2 - 100, 345))
        
        self.btn_fullscreen.text = "ON" if is_fullscreen else "OFF"
        self.btn_fullscreen.bg_color = GREEN if is_fullscreen else DARK_GRAY
        self.btn_fullscreen.draw(self.surface, self.mouse_pos)

        music_y = 400
        lbl = self.big_font.render("Music Player", True, CYAN)
        self.surface.blit(lbl, (SCREEN_WIDTH//2 - lbl.get_width()//2, music_y))
        
        display_name = current_track_name if len(current_track_name) < 20 else current_track_name[:17] + "..."
        track_surf = self.font.render(display_name, True, WHITE)
        self.surface.blit(track_surf, (SCREEN_WIDTH//2 - track_surf.get_width()//2, 460))

        self.btn_prev_music.draw(self.surface, self.mouse_pos)
        self.btn_next_music.draw(self.surface, self.mouse_pos)
        self.btn_music_mode.text = mode_text
        self.btn_music_mode.draw(self.surface, self.mouse_pos)
        
        self.btn_back.draw(self.surface, self.mouse_pos)
        self.btn_reset_defaults.draw(self.surface, self.mouse_pos)

    def draw_achievements_screen(self, achieve_manager, scroll_y):
        self.surface.fill(BG_COLOR)
        title = self.title_font.render("TROPHIES", True, PURPLE)
        self.surface.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 20))

        ach_list = achieve_manager.get_all_achievements()
        unlocked_count = sum(1 for a in ach_list if a["unlocked"])
        count_txt = self.font.render(f"Unlocked: {unlocked_count}/{len(ach_list)}", True, WHITE)
        self.surface.blit(count_txt, (SCREEN_WIDTH//2 - count_txt.get_width()//2, 70))
        
        list_rect = pygame.Rect(40, 110, SCREEN_WIDTH - 80, SCREEN_HEIGHT - 180)
        pygame.draw.rect(self.surface, DARK_GRAY, list_rect)
        pygame.draw.rect(self.surface, WHITE, list_rect, 2)

        clip_rect = self.surface.get_clip()
        self.surface.set_clip(list_rect)
        
        item_h = 70
        start_draw_y = 120 + scroll_y
        
        for i, ach in enumerate(ach_list):
            y_pos = start_draw_y + i * (item_h + 10)
            if 100 < y_pos + item_h and y_pos < SCREEN_HEIGHT - 60:
                box_color = (60, 60, 80) if ach["unlocked"] else (30, 30, 30)
                border_color = YELLOW if ach["unlocked"] else GRAY
                item_rect = pygame.Rect(50, y_pos, SCREEN_WIDTH - 100, item_h)
                pygame.draw.rect(self.surface, box_color, item_rect, border_radius=8)
                pygame.draw.rect(self.surface, border_color, item_rect, 2, border_radius=8)
                
                text_color = WHITE if ach["unlocked"] else GRAY
                name_surf = self.achieve_font.render(ach["name"], True, text_color)
                desc_surf = self.desc_font.render(ach["desc"], True, text_color)
                self.surface.blit(name_surf, (item_rect.x + 15, item_rect.y + 10))
                self.surface.blit(desc_surf, (item_rect.x + 15, item_rect.y + 40))
                
                status_txt = "UNLOCKED" if ach["unlocked"] else "LOCKED"
                status_color = GREEN if ach["unlocked"] else RED
                status_surf = self.font.render(status_txt, True, status_color)
                self.surface.blit(status_surf, (item_rect.right - 100, item_rect.centery - 10))

        self.surface.set_clip(clip_rect)
        self.btn_back.draw(self.surface, self.mouse_pos)

    def draw_unlocked_screen(self, discovered_words, scroll_y):
        self.surface.fill(BG_COLOR)
        title = self.title_font.render("MY COLLECTION", True, YELLOW)
        self.surface.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 20))

        count_txt = self.font.render(f"Total Unlocked: {len(discovered_words)}", True, WHITE)
        self.surface.blit(count_txt, (SCREEN_WIDTH//2 - count_txt.get_width()//2, 70))
        
        list_rect = pygame.Rect(50, 110, SCREEN_WIDTH - 100, SCREEN_HEIGHT - 180)
        pygame.draw.rect(self.surface, DARK_GRAY, list_rect)
        pygame.draw.rect(self.surface, WHITE, list_rect, 2)

        clip_rect = self.surface.get_clip()
        self.surface.set_clip(list_rect)
        
        sorted_words = sorted(list(discovered_words))
        item_h = 30
        start_draw_y = 120 + scroll_y
        
        if not sorted_words:
             txt = self.font.render("(No words found yet. Play to unlock!)", True, GRAY)
             self.surface.blit(txt, (SCREEN_WIDTH//2 - txt.get_width()//2, 150))
        else:
            for i, word in enumerate(sorted_words):
                y_pos = start_draw_y + i * item_h
                if 100 < y_pos < SCREEN_HEIGHT - 60:
                    txt = self.font.render(f"{i+1}. {word}", True, GREEN)
                    self.surface.blit(txt, (70, y_pos))
                    
        self.surface.set_clip(clip_rect)
        self.btn_back.draw(self.surface, self.mouse_pos)

    def draw_dictionary_screen(self, dict_manager, scroll_y):
        self.surface.fill(BG_COLOR)
        title = self.title_font.render("DICTIONARY", True, WHITE)
        self.surface.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 20))

        search_query = self.input_dict.text
        if search_query:
            all_words = dict_manager.search_words(search_query)
            hint_msg = "Filtering..."
            hint_color = YELLOW
        else:
            all_words = dict_manager.get_all_words_sorted()
            hint_msg = "Type to Search or Add"
            hint_color = GRAY

        self.input_dict.draw(self.surface)
        self.btn_add_word.draw(self.surface, self.mouse_pos)
        
        hint = self.font.render(hint_msg, True, hint_color)
        self.surface.blit(hint, (SCREEN_WIDTH//2 - 80, 120))

        list_rect = pygame.Rect(50, 150, SCREEN_WIDTH - 100, SCREEN_HEIGHT - 220)
        pygame.draw.rect(self.surface, DARK_GRAY, list_rect)
        pygame.draw.rect(self.surface, WHITE, list_rect, 2)
        
        clip_rect = self.surface.get_clip()
        self.surface.set_clip(list_rect)
        
        item_h = 30
        start_draw_y = 160 + scroll_y
        
        if not all_words and search_query:
            txt = self.font.render(f"No match for '{search_query}'", True, (200, 100, 100))
            self.surface.blit(txt, (70, 170))
        else:
            for i, word in enumerate(all_words):
                y_pos = start_draw_y + i * item_h
                if 150 < y_pos < SCREEN_HEIGHT - 80:
                    color = GREEN if word == search_query.upper() else WHITE
                    txt = self.font.render(f"- {word}", True, color)
                    self.surface.blit(txt, (70, y_pos))
        
        self.surface.set_clip(clip_rect)
        self.btn_back.draw(self.surface, self.mouse_pos)

    def draw_tutorial_screen(self):
        self.surface.fill(BG_COLOR)
        title = self.title_font.render("HOW TO PLAY", True, CYAN)
        self.surface.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 30))
        
        lines = [
            "1. Use ARROWS to move and rotate.",
            "2. HOLD DOWN for Fast Drop.",
            "3. Fill lines to clear them.",
            "4. Form WORDS (3+ letters) for huge points.",
            "5. Word clear triggers special effects!",
            "6. Use Menu button for options."
        ]
        
        for i, line in enumerate(lines):
            txt = self.font.render(line, True, WHITE)
            self.surface.blit(txt, (50, 120 + i*40))
            
        self.btn_back.draw(self.surface, self.mouse_pos)

    def draw_sidebar(self, score, last_words_info, unique_count, next_pieces):
        x_offset = GRID_WIDTH * TILE_SIZE
        rect = pygame.Rect(x_offset, 0, SIDEBAR_WIDTH, SCREEN_HEIGHT)
        pygame.draw.rect(self.surface, (30, 30, 40), rect)
        
        next_label = self.big_font.render("NEXT", True, WHITE)
        self.surface.blit(next_label, (x_offset + 20, 20))
        
        preview_x = x_offset + 50
        start_y = 60
        for i, piece in enumerate(next_pieces):
            piece.draw_preview(self.surface, preview_x, start_y + i * 80)
            
        base_y = 320
        score_lbl = self.font.render("SCORE:", True, WHITE)
        score_val = self.big_font.render(str(score), True, GREEN)
        self.surface.blit(score_lbl, (x_offset+20, base_y))
        self.surface.blit(score_val, (x_offset+20, base_y+25))
        
        self.btn_menu_ingame.draw(self.surface, self.mouse_pos)
        
        log_y = base_y + 100
        log_lbl = self.font.render("LOGS:", True, WHITE)
        self.surface.blit(log_lbl, (x_offset+20, log_y))
        
        for i, info in enumerate(last_words_info[-4:]):
            color = YELLOW if "NEW" in info else WHITE
            if "LINE" in info: color = CYAN
            txt = self.font.render(info, True, color)
            self.surface.blit(txt, (x_offset+20, log_y + 25 + i*20))

    def draw_ingame_menu_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.surface.blit(overlay, (0,0))
        
        title = self.title_font.render("PAUSED", True, WHITE)
        self.surface.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 80))
        
        self.btn_resume.draw(self.surface, self.mouse_pos)
        self.btn_save.draw(self.surface, self.mouse_pos)
        self.btn_setting_sub.draw(self.surface, self.mouse_pos)
        self.btn_unlocked_sub.draw(self.surface, self.mouse_pos)
        self.btn_achievements_sub.draw(self.surface, self.mouse_pos)
        self.btn_dict_sub.draw(self.surface, self.mouse_pos)
        self.btn_quit_main.draw(self.surface, self.mouse_pos)

    def draw_message(self, message):
        text = self.big_font.render(message, True, CYAN)
        rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        bg_rect = rect.inflate(40, 40)
        pygame.draw.rect(self.surface, BLACK, bg_rect)
        pygame.draw.rect(self.surface, WHITE, bg_rect, 2)
        self.surface.blit(text, rect)

    def draw_game_over(self, score, high_score, unlocked_count):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        self.surface.blit(overlay, (0,0))

        text = self.big_font.render("GAME OVER", True, RED)
        rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 90))
        self.surface.blit(text, rect)
        
        score_surf = self.font.render(f"Score: {score}", True, WHITE)
        high_surf = self.font.render(f"Best: {high_score}", True, YELLOW)
        word_surf = self.font.render(f"Words Unlocked: {unlocked_count}", True, CYAN)

        score_rect = score_surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 40))
        high_rect = high_surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 10))
        word_rect = word_surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20))

        self.surface.blit(score_surf, score_rect)
        self.surface.blit(high_surf, high_rect)
        self.surface.blit(word_surf, word_rect)

        self.btn_gameover_restart.draw(self.surface, self.mouse_pos)
        self.btn_gameover_unlocked.draw(self.surface, self.mouse_pos)
        self.btn_gameover_achievements.draw(self.surface, self.mouse_pos)
        self.btn_gameover_menu.draw(self.surface, self.mouse_pos)

    def draw_achievement_notification(self, achievements):
        if not achievements: return
        start_y = 20
        for ach_data in achievements:
            name = ach_data['name']
            rect = pygame.Rect(SCREEN_WIDTH - 260, start_y, 240, 60)
            pygame.draw.rect(self.surface, PURPLE, rect, border_radius=10)
            pygame.draw.rect(self.surface, YELLOW, rect, 2, border_radius=10)
            
            title = self.font.render("ACHIEVEMENT!", True, YELLOW)
            name_surf = self.achieve_font.render(name, True, WHITE)
            
            self.surface.blit(title, (rect.x + 10, rect.y + 5))
            self.surface.blit(name_surf, (rect.x + 10, rect.y + 30))
            
            start_y += 70