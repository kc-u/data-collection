import os

# ================= 設定區 =================
# 1. 你的 labels 資料夾路徑
# (請確認這是你要處理的資料夾，例如 Bitter Melon 的資料夾)
labels_folder = r'C:\Users\TMP-214\Pictures\fridge\3_starch\labels'

# 2. 你要「保留並合併」的舊編號清單
# 只要是 0 (翠玉) 或 1 (白玉)，程式都會把它們留下來
target_old_ids = [0]

# 3. 你要改成的「新」編號
# 把它們統一改成 69 (苦瓜)
new_class_id = 3
# ==========================================

def merge_and_filter_classes():
    if not os.path.exists(labels_folder):
        print("找不到資料夾，請確認路徑。")
        return

    txt_files = [f for f in os.listdir(labels_folder) if f.endswith('.txt')]
    print(f"正在處理 {len(txt_files)} 個檔案...")
    print(f"規則：將類別 {target_old_ids} 合併並改為 {new_class_id}，其餘類別刪除。\n")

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
                # 轉成整數以便比對
                try:
                    current_id = int(parts[0])
                except ValueError:
                    continue # 跳過格式錯誤的行
                
                # 關鍵邏輯：檢查 ID 是否在我們的「清單」裡面
                if current_id in target_old_ids:
                    # 修改編號為新 ID
                    parts[0] = str(new_class_id)
                    # 組合回字串
                    new_line = " ".join(parts) + "\n"
                    new_lines.append(new_line)
                    kept_lines_count += 1
                else:
                    # 不在清單內的類別 (雜物) 直接忽略
                    removed_lines_count += 1

        # 寫入過濾後的內容 (這會覆蓋原始檔案)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
            
        # 統計：如果這個檔案變成空的
        if len(new_lines) == 0:
            empty_files_count += 1

    print("=== 處理完成 ===")
    print(f"保留並合併的框框數量: {kept_lines_count} (變成了 ID {new_class_id})")
    print(f"刪除的雜物框框數量:   {removed_lines_count}")
    print(f"變為空白的標註檔數量: {empty_files_count} (純背景圖)")

if __name__ == '__main__':
    merge_and_filter_classes()