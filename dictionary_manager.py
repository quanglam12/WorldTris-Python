# dictionary_manager.py
import os

class DictionaryManager:
    def __init__(self, filepath='dictionary.txt'):
        self.words = set()          # Set dùng để tra cứu nhanh O(1)
        self.all_words_list = []    # List dùng để lưu thứ tự và giới hạn version
        self.filepath = filepath
        self.load_dictionary()

    def load_dictionary(self):
        self.words = set()
        self.all_words_list = []
        
        if not os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'w') as f:
                    f.write("PYTHON\nGAME\n")
            except: pass
            self.words = {'PYTHON', 'GAME'}
            self.all_words_list = ['PYTHON', 'GAME']
            return

        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    clean_word = line.strip().upper()
                    if len(clean_word) >= 2:
                        self.words.add(clean_word)
                        self.all_words_list.append(clean_word)
            print(f"Loaded {len(self.words)} words.")
        except Exception as e:
            print(f"Error loading dict: {e}")

    def is_valid_word(self, word):
        return word.upper() in self.words

    def check_add_status(self, word):
        clean_word = word.strip().upper()
        if len(clean_word) < 2:
            return "Too short (< 2 chars)"
        if clean_word in self.words:
            return "Word already exists!"
        return "OK"

    def add_word(self, word):
        """Thêm từ mới: Append vào cả Set, List và File"""
        clean_word = word.strip().upper()
        
        status = self.check_add_status(clean_word)
        if status != "OK":
            return False
        
        self.words.add(clean_word)
        self.all_words_list.append(clean_word)
        
        try:
            with open(self.filepath, 'a', encoding='utf-8') as f:
                f.write("\n" + clean_word)
            return True
        except Exception as e:
            print(f"Error saving word: {e}")
            return False

    def get_all_words_sorted(self):
        return sorted(list(self.words))

    def search_words(self, query):
        query = query.upper().strip()
        if not query:
            return self.get_all_words_sorted()
        # Tìm từ bắt đầu bằng query
        filtered_words = [w for w in self.words if w.startswith(query)]
        return sorted(filtered_words)

    # --- CÁC HÀM MỚI CHO TÍNH NĂNG ANTI-CHEAT ---
    
    def get_word_count(self):
        """Lấy số lượng từ hiện tại (dùng làm version khi save)"""
        return len(self.all_words_list)

    def apply_limit(self, count):
        """
        Giới hạn từ điển chỉ dùng 'count' từ đầu tiên.
        Dùng khi load game cũ để tránh dùng từ mới thêm sau này.
        """
        if count is None or count >= len(self.all_words_list):
            self.reset_limit() # Nếu count lỗi hoặc lớn hơn hiện tại, dùng tất cả
            return

        # Chỉ lấy slice danh sách từ đầu đến count
        limited_list = self.all_words_list[:count]
        self.words = set(limited_list)
        print(f"Dictionary restricted to first {count} words.")

    def reset_limit(self):
        """Khôi phục dùng toàn bộ từ điển (cho New Game)"""
        self.words = set(self.all_words_list)
        print(f"Dictionary reset to full {len(self.words)} words.")