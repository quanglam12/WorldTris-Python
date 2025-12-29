# main.py
import pygame
import sys
import json
import os
import random
from settings import *
from grid import Grid
from tetromino import Tetromino, Block
from dictionary_manager import DictionaryManager
from achievements import AchievementManager
from ui import UI, Slider

SETTINGS_FILE = "settings.json"
SAVE_FILE = "savegame.json"

MUSIC_END_EVENT = pygame.USEREVENT + 1

class DataManager:
    @staticmethod
    def load_settings():
        defaults = {
            "music_vol": DEFAULT_MUSIC_VOL,
            "sfx_vol": DEFAULT_SFX_VOL,
            "game_speed": DEFAULT_GAME_SPEED,
            "high_score": 0,
            "current_track": 0,
            "playback_mode": "LOOP_ALL",
            "fullscreen": DEFAULT_FULLSCREEN
        }
        if not os.path.exists(SETTINGS_FILE): return defaults
        try:
            with open(SETTINGS_FILE, 'r') as f:
                data = json.load(f)
                for key, value in defaults.items():
                    if key not in data: data[key] = value
                return data
        except: return defaults

    @staticmethod
    def save_settings(music_vol, sfx_vol, game_speed, high_score, current_track, playback_mode, fullscreen):
        data = {
            "music_vol": music_vol,
            "sfx_vol": sfx_vol,
            "game_speed": game_speed,
            "high_score": high_score,
            "current_track": current_track,
            "playback_mode": playback_mode,
            "fullscreen": fullscreen
        }
        try:
            with open(SETTINGS_FILE, 'w') as f: json.dump(data, f)
        except: pass

    @staticmethod
    def save_game(grid, score, discovered_words, dict_version, unlocked_achievements):
        grid_data = []
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                block = grid.grid[y][x]
                if block:
                    grid_data.append({'x': x, 'y': y, 'letter': block.letter})
        
        data = {
            'score': score,
            'discovered_words': list(discovered_words),
            'dict_version': dict_version,
            'unlocked_achievements': list(unlocked_achievements),
            'grid_blocks': grid_data
        }
        try:
            with open(SAVE_FILE, 'w') as f: json.dump(data, f)
            return True
        except: return False

    @staticmethod
    def load_game(grid_obj):
        if not os.path.exists(SAVE_FILE): return None, None, None, None
        try:
            with open(SAVE_FILE, 'r') as f: data = json.load(f)
            score = data.get('score', 0)
            words = set(data.get('discovered_words', []))
            dict_version = data.get('dict_version', 0)
            unlocked_achievements = set(data.get('unlocked_achievements', []))
            
            grid_obj.grid = [[None]*GRID_WIDTH for _ in range(GRID_HEIGHT)]
            for b in data.get('grid_blocks', []):
                if 0 <= b['x'] < GRID_WIDTH and 0 <= b['y'] < GRID_HEIGHT:
                    grid_obj.grid[b['y']][b['x']] = Block(b['x'], b['y'], b['letter'])
            
            return score, words, dict_version, unlocked_achievements
        except: return None, None, None, None

class SoundManager:
    def __init__(self, initial_track_idx=0, initial_mode="LOOP_ALL"):
        self.sounds = {}
        self.music_files = []
        self.current_track_index = initial_track_idx
        self.playback_mode = initial_mode
        
        self.files_map = {
            'move': 'sounds/move.wav',
            'rotate': 'sounds/rotate.wav',
            'drop': 'sounds/drop.wav',
            'match': 'sounds/match.wav',
            'explode': 'sounds/explode.wav', 
            'achievement': 'sounds/achievement.wav',
            'gameover': 'sounds/gameover.wav',
            'click': 'sounds/click.wav'
        }
        
        if not os.path.exists('sounds'):
            try: os.makedirs('sounds')
            except: pass

        for name, path in self.files_map.items():
            if os.path.exists(path):
                try: self.sounds[name] = pygame.mixer.Sound(path)
                except: pass

        if os.path.exists('sounds'):
            for f in os.listdir('sounds'):
                if f.lower().endswith(('.mp3', '.ogg')):
                    self.music_files.append(os.path.join('sounds', f))
        self.music_files.sort()
        pygame.mixer.music.set_endevent(MUSIC_END_EVENT)

    def play_music(self):
        if not self.music_files: return
        if self.current_track_index >= len(self.music_files): self.current_track_index = 0
        try:
            pygame.mixer.music.load(self.music_files[self.current_track_index])
            pygame.mixer.music.play()
        except: pass

    def on_music_end(self):
        if not self.music_files: return
        if self.playback_mode == "LOOP_ONE": self.play_music()
        elif self.playback_mode == "LOOP_ALL":
            self.current_track_index = (self.current_track_index + 1) % len(self.music_files)
            self.play_music()
        elif self.playback_mode == "SHUFFLE":
            if len(self.music_files) > 1:
                new_idx = self.current_track_index
                while new_idx == self.current_track_index:
                    new_idx = random.randint(0, len(self.music_files) - 1)
                self.current_track_index = new_idx
            self.play_music()

    def next_track(self):
        if not self.music_files: return
        self.current_track_index = (self.current_track_index + 1) % len(self.music_files)
        self.play_music()

    def prev_track(self):
        if not self.music_files: return
        self.current_track_index = (self.current_track_index - 1) % len(self.music_files)
        self.play_music()

    def toggle_mode(self):
        modes = ["LOOP_ONE", "LOOP_ALL", "SHUFFLE"]
        try: self.playback_mode = modes[(modes.index(self.playback_mode) + 1) % 3]
        except: self.playback_mode = "LOOP_ALL"

    def get_current_track_name(self):
        if not self.music_files or self.current_track_index >= len(self.music_files): return "No Music"
        return os.path.basename(self.music_files[self.current_track_index])

    def update_volume(self, music_vol, sfx_vol):
        pygame.mixer.music.set_volume(music_vol / 100.0)
        for s in self.sounds.values(): s.set_volume(sfx_vol / 100.0)

    def play(self, name):
        if name in self.sounds: self.sounds[name].play()

    def play_file(self, filepath):
        if not os.path.exists(filepath): return
        try:
            snd = pygame.mixer.Sound(filepath)
            vol = 0.5
            if 'click' in self.sounds:
                vol = self.sounds['click'].get_volume()
            snd.set_volume(vol)
            snd.play()
        except: pass

def main():
    pygame.init()
    pygame.mixer.init()
    
    # --- LOAD SETTINGS & INIT DISPLAY ---
    game_data = DataManager.load_settings()
    music_vol = game_data["music_vol"]
    sfx_vol = game_data["sfx_vol"]
    game_speed_base = game_data["game_speed"]
    high_score = game_data["high_score"]
    is_fullscreen = game_data.get("fullscreen", False)
    
    # Cài đặt màn hình (Hỗ trợ Resize)
    flags = pygame.RESIZABLE
    if is_fullscreen:
        flags = pygame.FULLSCREEN | pygame.RESIZABLE
    
    # window: Cửa sổ thực tế hiển thị
    window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), flags)
    pygame.display.set_caption("WordTris Deluxe")
    
    # virtual_surface: Màn hình ảo (kích thước cố định để vẽ game)
    # Đây là bề mặt gốc mà game sẽ vẽ lên, sau đó mới scale ra window
    virtual_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    
    clock = pygame.time.Clock()

    dict_manager = DictionaryManager('dictionary.txt')
    ui_manager = UI(virtual_surface) # UI vẽ lên màn hình ảo
    achieve_manager = AchievementManager()
    
    sound_manager = SoundManager(game_data["current_track"], game_data["playback_mode"])
    sound_manager.update_volume(music_vol, sfx_vol)
    sound_manager.play_music()
    
    sl_music = Slider(SCREEN_WIDTH//2 - 100, 130, 200, 20, 0, 100, music_vol)
    sl_sfx = Slider(SCREEN_WIDTH//2 - 100, 210, 200, 20, 0, 100, sfx_vol)
    sl_speed = Slider(SCREEN_WIDTH//2 - 100, 290, 200, 20, 100, 1000, game_speed_base)

    current_state = 'MENU'
    previous_state = 'MENU'
    
    game_grid = None
    current_tetromino = None
    next_pieces = []
    score = 0
    discovered_words = set()
    log_messages = []
    
    anim_cells = []
    anim_start_time = 0
    dict_scroll_y = 0
    unlocked_scroll_y = 0
    achieve_scroll_y = 0 
    msg_text = ""
    msg_timer = 0
    fall_time = 0
    
    active_achievements_display = []
    achieve_display_start = 0

    # Các biến quản lý hiển thị
    scale = 1.0
    offset_x = 0
    offset_y = 0

    def start_new_game():
        nonlocal game_grid, current_tetromino, next_pieces, score, discovered_words, log_messages, high_score
        current_settings = DataManager.load_settings()
        high_score = current_settings["high_score"]
        
        dict_manager.reset_limit()
        game_grid = Grid(dict_manager)
        current_tetromino = Tetromino(GRID_WIDTH//2-1, 0)
        next_pieces = [Tetromino(GRID_WIDTH//2-1, 0) for _ in range(3)]
        score = 0
        discovered_words = set()
        log_messages = []

    start_new_game()

    while True:
        current_time = pygame.time.get_ticks()
        dt = clock.tick(FPS)
        
        # --- TÍNH TOÁN SCALE VÀ OFFSET ĐỂ GIỮ TỈ LỆ ---
        window_w, window_h = window.get_size()
        virtual_w, virtual_h = virtual_surface.get_size()
        
        ratio_w = window_w / virtual_w
        ratio_h = window_h / virtual_h
        
        # Chọn tỉ lệ nhỏ hơn để đảm bảo nội dung nằm trọn trong màn hình (Letterbox)
        scale = min(ratio_w, ratio_h)
        
        new_w = int(virtual_w * scale)
        new_h = int(virtual_h * scale)
        
        # Tính offset để căn giữa
        offset_x = (window_w - new_w) // 2
        offset_y = (window_h - new_h) // 2

        # --- EVENT HANDLING ---
        events = pygame.event.get()
        
        # Tính toán tọa độ chuột ảo dựa trên scale và offset mới
        raw_mouse_pos = pygame.mouse.get_pos()
        # Trừ offset rồi chia scale để ra tọa độ gốc
        virtual_mouse_x = int((raw_mouse_pos[0] - offset_x) / scale) if scale > 0 else 0
        virtual_mouse_y = int((raw_mouse_pos[1] - offset_y) / scale) if scale > 0 else 0
        virtual_mouse_pos = (virtual_mouse_x, virtual_mouse_y)
        
        # Cập nhật UI với chuột ảo
        ui_manager.update_mouse(virtual_mouse_pos)

        for event in events:
            if event.type == pygame.QUIT:
                DataManager.save_settings(music_vol, sfx_vol, game_speed_base, high_score, 
                                          sound_manager.current_track_index, sound_manager.playback_mode, is_fullscreen)
                pygame.quit(); sys.exit()
            
            # --- XỬ LÝ RESIZE ---
            if event.type == pygame.VIDEORESIZE:
                # Chỉ cần cập nhật window mode, các biến scale sẽ tự tính lại ở đầu vòng lặp
                window = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE | (pygame.FULLSCREEN if is_fullscreen else 0))
            
            # --- SCALE EVENT POSITIONS ---
            # Tạo event giả lập với tọa độ đã scale để truyền vào UI logic
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
                # Copy event và sửa pos
                event.pos = virtual_mouse_pos
                if hasattr(event, 'rel'):
                    event.rel = (int(event.rel[0] / scale), int(event.rel[1] / scale)) if scale > 0 else (0,0)

            if event.type == MUSIC_END_EVENT:
                sound_manager.on_music_end()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if current_state == 'PLAYING': current_state = 'INGAME_MENU'
                    elif current_state == 'INGAME_MENU': current_state = 'PLAYING'
                    elif current_state in ['DICTIONARY', 'SETTINGS', 'UNLOCKED', 'ACHIEVEMENTS']: 
                        if current_state == 'SETTINGS':
                            DataManager.save_settings(music_vol, sfx_vol, game_speed_base, high_score,
                                                      sound_manager.current_track_index, sound_manager.playback_mode, is_fullscreen)
                        current_state = previous_state
            
            if current_state == 'MENU':
                if ui_manager.btn_play.is_clicked(event):
                    sound_manager.play('click')
                    start_new_game(); current_state = 'PLAYING'
                elif ui_manager.btn_load.is_clicked(event):
                    sound_manager.play('click')
                    s, w, d_ver, ach_list = DataManager.load_game(game_grid)
                    if s is not None:
                        score, discovered_words = s, w
                        dict_manager.apply_limit(d_ver)
                        if ach_list: achieve_manager.set_unlocked(ach_list)
                        current_tetromino = Tetromino(GRID_WIDTH//2-1, 0)
                        current_state = 'PLAYING'
                        msg_text = "Game Loaded!"; msg_timer = current_time
                    else:
                        msg_text = "No Save File!"; msg_timer = current_time
                elif ui_manager.btn_tutorial.is_clicked(event): 
                    sound_manager.play('click'); current_state = 'TUTORIAL'
                elif ui_manager.btn_settings.is_clicked(event):
                    sound_manager.play('click')
                    previous_state = 'MENU'; current_state = 'SETTINGS'
                elif ui_manager.btn_unlocked.is_clicked(event):
                    sound_manager.play('click')
                    previous_state = 'MENU'; current_state = 'UNLOCKED'
                elif ui_manager.btn_achievements.is_clicked(event): 
                    sound_manager.play('click')
                    previous_state = 'MENU'; current_state = 'ACHIEVEMENTS'
                elif ui_manager.btn_dict.is_clicked(event):
                    sound_manager.play('click')
                    previous_state = 'MENU'; current_state = 'DICTIONARY'
                elif ui_manager.btn_quit.is_clicked(event):
                    sound_manager.play('click')
                    DataManager.save_settings(music_vol, sfx_vol, game_speed_base, high_score,
                                              sound_manager.current_track_index, sound_manager.playback_mode, is_fullscreen)
                    pygame.quit(); sys.exit()

            elif current_state == 'SETTINGS':
                if ui_manager.btn_back.is_clicked(event):
                    sound_manager.play('click')
                    DataManager.save_settings(music_vol, sfx_vol, game_speed_base, high_score,
                                              sound_manager.current_track_index, sound_manager.playback_mode, is_fullscreen)
                    current_state = previous_state
                
                vol_changed = False
                # Slider logic update: cần truyền thêm mouse_pos ảo
                if sl_music.handle_event(event, virtual_mouse_pos): music_vol = sl_music.val; vol_changed = True
                if sl_sfx.handle_event(event, virtual_mouse_pos): sfx_vol = sl_sfx.val; vol_changed = True
                if sl_speed.handle_event(event, virtual_mouse_pos): game_speed_base = sl_speed.val
                if vol_changed: sound_manager.update_volume(music_vol, sfx_vol)

                if ui_manager.btn_prev_music.is_clicked(event):
                    sound_manager.play('click'); sound_manager.prev_track()
                elif ui_manager.btn_next_music.is_clicked(event):
                    sound_manager.play('click'); sound_manager.next_track()
                elif ui_manager.btn_music_mode.is_clicked(event):
                    sound_manager.play('click'); sound_manager.toggle_mode()
                
                # --- FULLSCREEN TOGGLE ---
                if ui_manager.btn_fullscreen.is_clicked(event):
                    sound_manager.play('click')
                    is_fullscreen = not is_fullscreen
                    flags = pygame.RESIZABLE | (pygame.FULLSCREEN if is_fullscreen else 0)
                    window = pygame.display.set_mode((window.get_width(), window.get_height()), flags)
                
                # --- RESET DEFAULTS ---
                if ui_manager.btn_reset_defaults.is_clicked(event):
                    sound_manager.play('click')
                    music_vol = DEFAULT_MUSIC_VOL
                    sfx_vol = DEFAULT_SFX_VOL
                    game_speed_base = DEFAULT_GAME_SPEED
                    is_fullscreen = DEFAULT_FULLSCREEN
                    sl_music.val = music_vol; sl_music.update_knob_position()
                    sl_sfx.val = sfx_vol; sl_sfx.update_knob_position()
                    sl_speed.val = game_speed_base; sl_speed.update_knob_position()
                    sound_manager.update_volume(music_vol, sfx_vol)
                    
                    flags = pygame.RESIZABLE | (pygame.FULLSCREEN if is_fullscreen else 0)
                    window = pygame.display.set_mode((window.get_width(), window.get_height()), flags)
                    msg_text = "Settings Reset!"; msg_timer = current_time

            elif current_state == 'DICTIONARY':
                if ui_manager.btn_back.is_clicked(event): 
                    sound_manager.play('click'); current_state = previous_state
                if event.type == pygame.MOUSEWHEEL:
                    dict_scroll_y += event.y * 20; dict_scroll_y = min(0, dict_scroll_y)
                
                prev_text = ui_manager.input_dict.text
                res = ui_manager.input_dict.handle_event(event)
                if ui_manager.input_dict.text != prev_text: dict_scroll_y = 0
                
                if res: 
                    if dict_manager.add_word(res):
                        ui_manager.input_dict.text = ""; msg_text = "Word Added!"; msg_timer = current_time; sound_manager.play('match')
                    else:
                        msg_text = dict_manager.check_add_status(res); msg_timer = current_time
                if ui_manager.btn_add_word.is_clicked(event):
                    sound_manager.play('click')
                    if dict_manager.add_word(ui_manager.input_dict.text):
                        ui_manager.input_dict.text = ""; msg_text = "Word Added!"; msg_timer = current_time; sound_manager.play('match')
                    else:
                        msg_text = dict_manager.check_add_status(ui_manager.input_dict.text); msg_timer = current_time

            elif current_state == 'UNLOCKED':
                if ui_manager.btn_back.is_clicked(event): 
                    sound_manager.play('click'); current_state = previous_state
                if event.type == pygame.MOUSEWHEEL:
                    unlocked_scroll_y += event.y * 20; unlocked_scroll_y = min(0, unlocked_scroll_y)

            elif current_state == 'ACHIEVEMENTS': 
                if ui_manager.btn_back.is_clicked(event):
                    sound_manager.play('click'); current_state = previous_state
                if event.type == pygame.MOUSEWHEEL:
                    achieve_scroll_y += event.y * 20; achieve_scroll_y = min(0, achieve_scroll_y)

            elif current_state == 'TUTORIAL':
                if ui_manager.btn_back.is_clicked(event): 
                    sound_manager.play('click'); current_state = 'MENU'

            elif current_state == 'INGAME_MENU':
                if ui_manager.btn_resume.is_clicked(event): 
                    sound_manager.play('click'); current_state = 'PLAYING'
                elif ui_manager.btn_save.is_clicked(event):
                    sound_manager.play('click')
                    if DataManager.save_game(game_grid, score, discovered_words, dict_manager.get_word_count(), achieve_manager.get_unlocked_list()):
                        msg_text = "Game Saved!"; msg_timer = current_time; sound_manager.play('match')
                    current_state = 'PLAYING'
                elif ui_manager.btn_setting_sub.is_clicked(event):
                    sound_manager.play('click')
                    previous_state = 'INGAME_MENU'; current_state = 'SETTINGS'
                elif ui_manager.btn_unlocked_sub.is_clicked(event):
                    sound_manager.play('click')
                    previous_state = 'INGAME_MENU'; current_state = 'UNLOCKED'
                elif ui_manager.btn_achievements_sub.is_clicked(event): 
                    sound_manager.play('click')
                    previous_state = 'INGAME_MENU'; current_state = 'ACHIEVEMENTS'
                elif ui_manager.btn_dict_sub.is_clicked(event):
                    sound_manager.play('click')
                    previous_state = 'INGAME_MENU'; current_state = 'DICTIONARY'
                elif ui_manager.btn_quit_main.is_clicked(event):
                    sound_manager.play('click')
                    DataManager.save_settings(music_vol, sfx_vol, game_speed_base, high_score,
                                              sound_manager.current_track_index, sound_manager.playback_mode, is_fullscreen)
                    current_state = 'MENU'

            elif current_state == 'PLAYING':
                if ui_manager.btn_menu_ingame.is_clicked(event): 
                    sound_manager.play('click'); current_state = 'INGAME_MENU'
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        if not game_grid.check_collision(current_tetromino, dx=-1):
                            current_tetromino.move(-1, 0); sound_manager.play('move')
                    elif event.key == pygame.K_RIGHT:
                        if not game_grid.check_collision(current_tetromino, dx=1):
                            current_tetromino.move(1, 0); sound_manager.play('move')
                    elif event.key == pygame.K_UP:
                        current_tetromino.rotate(); sound_manager.play('rotate')
                        if game_grid.check_collision(current_tetromino):
                            current_tetromino.rotate(); current_tetromino.rotate(); current_tetromino.rotate()

            elif current_state == 'GAMEOVER':
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    start_new_game(); current_state = 'PLAYING'
                
                if ui_manager.btn_gameover_restart.is_clicked(event):
                    sound_manager.play('click')
                    start_new_game(); current_state = 'PLAYING'
                elif ui_manager.btn_gameover_unlocked.is_clicked(event):
                    sound_manager.play('click')
                    previous_state = 'GAMEOVER'; current_state = 'UNLOCKED'
                elif ui_manager.btn_gameover_achievements.is_clicked(event): 
                    sound_manager.play('click')
                    previous_state = 'GAMEOVER'; current_state = 'ACHIEVEMENTS'
                elif ui_manager.btn_gameover_menu.is_clicked(event):
                    sound_manager.play('click')
                    current_state = 'MENU'

        if current_state == 'PLAYING':
            keys = pygame.key.get_pressed()
            real_speed = FAST_DROP_SPEED if keys[pygame.K_DOWN] else game_speed_base
            
            if current_time - fall_time > real_speed:
                if not game_grid.check_collision(current_tetromino, dy=1):
                    current_tetromino.move(0, 1)
                else:
                    game_grid.add_tetromino(current_tetromino); sound_manager.play('drop')
                    scan_res = game_grid.scan_grid_for_words(discovered_words)
                    
                    if scan_res['cells']:
                        current_state = 'ANIMATING'; anim_start_time = current_time
                        anim_cells = scan_res['cells']; game_grid.highlight_cells = anim_cells
                        
                        has_words = len(scan_res['words']) > 0
                        has_lines = scan_res['lines'] > 0
                        
                        if has_words:
                            sound_manager.play('explode')
                        if has_lines:
                            sound_manager.play('match')
                        
                        words_in_turn = []
                        for w in scan_res['words']:
                            words_in_turn.append(w)
                            pts = len(w) * 10
                            if w in discovered_words: score += pts * 2; log_messages.append(f"{w} (x2)")
                            else: score += pts * 4; discovered_words.add(w); log_messages.append(f"{w} (NEW!)")
                        if scan_res['lines'] > 0: score += scan_res['lines'] * 100; log_messages.append(f"LINES: {scan_res['lines']}")
                        
                        new_achs = achieve_manager.check_new_achievements(score, words_in_turn, len(discovered_words))
                        if new_achs:
                            active_achievements_display.extend(new_achs)
                            achieve_display_start = current_time
                            
                            if new_achs:
                                sound_manager.play_file(new_achs[0]['sound'])

                    else:
                        current_tetromino = next_pieces.pop(0); next_pieces.append(Tetromino(GRID_WIDTH//2-1, 0))
                        if game_grid.check_collision(current_tetromino):
                            current_state = 'GAMEOVER'; sound_manager.play('gameover')
                            if score > high_score:
                                high_score = score
                                DataManager.save_settings(music_vol, sfx_vol, game_speed_base, high_score,
                                                          sound_manager.current_track_index, sound_manager.playback_mode, is_fullscreen)
                fall_time = current_time

        elif current_state == 'ANIMATING':
            if current_time - anim_start_time > ANIMATION_DURATION:
                game_grid.highlight_cells = []
                game_grid.remove_cells_and_apply_gravity(anim_cells)
                current_state = 'PLAYING'
                current_tetromino = next_pieces.pop(0); next_pieces.append(Tetromino(GRID_WIDTH//2-1, 0))
                if game_grid.check_collision(current_tetromino):
                    current_state = 'GAMEOVER'; sound_manager.play('gameover')
                    if score > high_score:
                        high_score = score
                        DataManager.save_settings(music_vol, sfx_vol, game_speed_base, high_score,
                                                  sound_manager.current_track_index, sound_manager.playback_mode, is_fullscreen)

        # --- DRAWING (SCALE) ---
        # 1. Vẽ tất cả lên virtual_surface (màn hình ảo cố định)
        virtual_surface.fill(BG_COLOR)

        if current_state == 'MENU': ui_manager.draw_main_menu()
        elif current_state == 'SETTINGS':
            ui_manager.draw_settings_screen(sl_music, sl_sfx, sl_speed, 
                                            sound_manager.get_current_track_name(), sound_manager.playback_mode, is_fullscreen)
        elif current_state == 'DICTIONARY': ui_manager.draw_dictionary_screen(dict_manager, dict_scroll_y)
        elif current_state == 'UNLOCKED': ui_manager.draw_unlocked_screen(discovered_words, unlocked_scroll_y)
        elif current_state == 'ACHIEVEMENTS': ui_manager.draw_achievements_screen(achieve_manager, achieve_scroll_y) 
        elif current_state == 'TUTORIAL': ui_manager.draw_tutorial_screen()
        elif current_state in ['PLAYING', 'INGAME_MENU', 'ANIMATING', 'GAMEOVER']:
            game_grid.draw(virtual_surface, is_animating=(current_state=='ANIMATING'))
            if current_state != 'ANIMATING': current_tetromino.draw(virtual_surface)
            ui_manager.draw_sidebar(score, log_messages, len(discovered_words), next_pieces)
            if current_state == 'INGAME_MENU': ui_manager.draw_ingame_menu_overlay()
            elif current_state == 'GAMEOVER': ui_manager.draw_game_over(score, high_score, len(discovered_words))
            
            if active_achievements_display:
                if current_time - achieve_display_start < ACHIEVEMENT_DURATION:
                    ui_manager.draw_achievement_notification(active_achievements_display)
                else:
                    active_achievements_display = []
        
        if current_time - msg_timer < 1500: ui_manager.draw_message(msg_text)

        # 2. Scale virtual_surface và vẽ lên window thật
        # Xóa màn hình thật (viền đen)
        window.fill(BLACK)
        
        # Dùng smoothscale để giảm răng cưa/mờ
        scaled_surface = pygame.transform.smoothscale(virtual_surface, (new_w, new_h))
        window.blit(scaled_surface, (offset_x, offset_y))

        pygame.display.flip()

if __name__ == "__main__":
    main()