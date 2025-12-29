
class AchievementManager:
    def __init__(self):
        self.unlocked_ids = set()
        
        # Danh sách định nghĩa thành tựu
        self.definitions = {
            "first_blood": {
                "name": "First Word!",
                "desc": "Find your first word.",
                "condition": lambda s, w_list, count: count >= 1,
                "sound_file": "sounds/achieve_easy.wav" 
            },
            "score_500": {
                "name": "Rookie Scorer",
                "desc": "Reach 500 points.",
                "condition": lambda s, w_list, count: s >= 500,
                "sound_file": "sounds/achieve_easy.wav"
            },
            "score_2000": {
                "name": "Pro Scorer",
                "desc": "Reach 2000 points.",
                "condition": lambda s, w_list, count: s >= 2000,
                "sound_file": "sounds/achieve_medium.wav"
            },
            "score_5000": {
                "name": "Word Master",
                "desc": "Reach 5000 points.",
                "condition": lambda s, w_list, count: s >= 5000,
                "sound_file": "sounds/achieve_hard.wav"
            },
            "long_word": {
                "name": "Linguist",
                "desc": "Find a word with 5+ letters.",
                "condition": lambda s, w_list, count: any(len(w) >= 5 for w in w_list),
                "sound_file": "sounds/achieve_medium.wav"
            },
            "combo_master": {
                "name": "Combo Master",
                "desc": "Find 2+ words at once.",
                "condition": lambda s, w_list, count: len(w_list) >= 2,
                "sound_file": "sounds/achieve_hard.wav"
            },
            "collector_10": {
                "name": "Collector",
                "desc": "Unlock 10 unique words.",
                "condition": lambda s, w_list, count: count >= 10,
                "sound_file": "sounds/achieve_easy.wav"
            },
            "collector_50": {
                "name": "Dictionary",
                "desc": "Unlock 50 unique words.",
                "condition": lambda s, w_list, count: count >= 50,
                "sound_file": "sounds/achieve_hard.wav"
            },
            "Vietnam": {
                "name": "Vietnamese",
                "desc": "Find a SPECIAL word!",
                "condition": lambda s, w_list, count: "VIETNAM" in w_list,
                "sound_file": "sounds/vietnamoi.wav"
            },
            "Python": {
                "name": "Python code",
                "desc": "Find a SPECIAL word!",
                "condition": lambda s, w_list, count: "PYTHON" in w_list,
                "sound_file": "sounds/python.wav"
            }
        }

    def set_unlocked(self, unlocked_list):
        self.unlocked_ids = set(unlocked_list)

    def check_new_achievements(self, score, words_found_in_turn, total_unique_words_count):
        """
        Trả về danh sách các thành tựu mới đạt được (kèm thông tin âm thanh)
        Output: List of dict {'name': str, 'sound': str}
        """
        new_unlocks = []
        
        for ach_id, data in self.definitions.items():
            if ach_id not in self.unlocked_ids:
                try:
                    # Gọi hàm condition với các tham số tương ứng
                    if data["condition"](score, words_found_in_turn, total_unique_words_count):
                        self.unlocked_ids.add(ach_id)
                        new_unlocks.append({
                            "name": data["name"],
                            "sound": data.get("sound_file", "sounds/achievement.wav")
                        })
                except Exception as e:
                    print(f"Error checking achievement {ach_id}: {e}")
                    
        return new_unlocks

    def get_unlocked_list(self):
        return list(self.unlocked_ids)
    
    def get_all_achievements(self):
        """Trả về danh sách tất cả thành tựu kèm trạng thái đã mở khóa hay chưa"""
        result = []
        for ach_id, data in self.definitions.items():
            result.append({
                "id": ach_id,
                "name": data["name"],
                "desc": data["desc"],
                "unlocked": ach_id in self.unlocked_ids
            })
        return result