import os

# 設定基礎路徑 (使用 r 前綴來處理 Windows 的反斜線)
base_path = r"C:\Users\TMP-214\Pictures\fridge"

# 要建立的資料夾名稱列表
folders = [
    "3_starch",
    "9_pepper",
    "15_carrot",
    "21_fish",
    "27_potato",
    "33_goji_berry",
    "39_chili_sauce",
    "45_five_spice_powder",
    "51_sesame",
    "57_cheese",
    "63_sweet_potato",
    "69_bitter_melon",
    "75_lemon",
    "81_lotus_seed",
    "87_powder",
    "93_oyster",
    "99_fermented_bean_curd"
]

def create_folders():
    print(f"準備在 {base_path} 建立資料夾...\n")
    
    for folder in folders:
        # 組合完整的路徑
        full_path = os.path.join(base_path, folder)
        
        try:
            # exist_ok=True 表示如果資料夾已存在，不會報錯
            os.makedirs(full_path, exist_ok=True)
            print(f"[成功] 已建立: {folder}")
        except Exception as e:
            print(f"[失敗] 無法建立 {folder}: {e}")

    print("\n所有操作已完成。")

if __name__ == "__main__":
    create_folders()