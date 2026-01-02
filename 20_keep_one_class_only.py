import os

# ================= 設定區 =================
# 1. 你的 labels 資料夾路徑
labels_folder = r'C:\Users\TMP-214\Pictures\fridge\3_starch\labels'

# 2. 你要「保留」的那個舊編號 (原本資料集裡，食材是多少？)
# 假設原本資料集裡，紅蘿蔔是 1 (請根據實際情況修改)
target_old_id = 0

# 3. 你要改成的「新」編號 (你的系統裡，食材是多少？)
# 例如紅蘿蔔在你的系統是 15
new_class_id = 3
# ==========================================

def filter_and_keep_only_target():
    if not os.path.exists(labels_folder):
        print("找不到資料夾，請確認路徑。")
        return

    txt_files = [f for f in os.listdir(labels_folder) if f.endswith('.txt')]
    print(f"正在處理 {len(txt_files)} 個檔案...")
    print(f"規則：只保留類別 {target_old_id} (並改為 {new_class_id})，其餘類別全部刪除。\n")

    kept_lines_count = 0
    removed_lines_count = 0
    empty_files_count = 0

    for filename in txt_files:
        file_path = os.path.join(labels_folder, filename)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        new_lines = []
        
        for line in lines:
            parts = line.strip().split()
            
            # 確保格式正確
            if len(parts) >= 5:
                current_id = parts[0]
                
                # 關鍵邏輯：只有當 ID 等於我們要找的 target_old_id 才保留
                if current_id == str(target_old_id):
                    # 修改編號
                    parts[0] = str(new_class_id)
                    # 組合回字串
                    new_line = " ".join(parts) + "\n"
                    new_lines.append(new_line)
                    kept_lines_count += 1
                else:
                    # 其他類別 (碗、盤子) 直接忽略，不加入 new_lines
                    removed_lines_count += 1

        # 寫入過濾後的內容 (這會覆蓋原始檔案)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
            
        # 統計：如果這個檔案變成空的 (代表這張圖只有碗盤，沒有食材)
        if len(new_lines) == 0:
            empty_files_count += 1

    print("=== 處理完成 ===")
    print(f"保留並重編號的框框數量: {kept_lines_count}")
    print(f"刪除的雜物框框數量:     {removed_lines_count}")
    print(f"變為空白的標註檔數量:   {empty_files_count} (這些圖變成了純背景圖)")

if __name__ == '__main__':
    # 再次提醒：執行前建議備份 labels 資料夾，以免刪錯
    filter_and_keep_only_target()