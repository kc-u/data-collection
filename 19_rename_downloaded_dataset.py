import os

# ================= 設定區 =================
# 1. 指定包含 images 和 labels 的上層資料夾路徑
target_folder = r'C:\Users\TMP-214\Pictures\fridge\3_starch'

# 2. 設定新檔名的前綴 (例如 "15" 會變成 15_01, 15_02...)
prefix = "3"

# 3. 起始編號 (通常是 1)
start_index = 1
# ==========================================

def batch_rename_yolo_pairs():
    images_dir = os.path.join(target_folder, 'images')
    labels_dir = os.path.join(target_folder, 'labels')

    # 檢查路徑
    if not os.path.exists(images_dir) or not os.path.exists(labels_dir):
        print(f"錯誤：找不到 images 或 labels 資料夾於 {target_folder}")
        return

    # 取得所有圖片檔案
    # 支援常見圖片格式
    valid_exts = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')
    files = os.listdir(images_dir)
    
    # 過濾出圖片並排序 (排序很重要，確保每次執行順序一樣，或者依照原檔名順序)
    image_files = [f for f in files if f.lower().endswith(valid_exts)]
    image_files.sort()

    print(f"找到 {len(image_files)} 張圖片，準備開始重新命名...")

    count = 0
    for i, filename in enumerate(image_files):
        # 取得目前的編號
        idx = start_index + i
        
        # 原始檔名 (不含副檔名) 與 副檔名
        name_part, ext = os.path.splitext(filename)
        
        # 建立新檔名 (例如: 15_01.jpg)
        # :02d 代表補零到2位數 (01, 02...)，若圖片很多建議改成 :03d (001, 002...)
        new_name_base = f"{prefix}_{idx:02d}"
        
        new_img_name = f"{new_name_base}{ext}"
        new_txt_name = f"{new_name_base}.txt"

        # --- 處理路徑 ---
        src_img_path = os.path.join(images_dir, filename)
        dst_img_path = os.path.join(images_dir, new_img_name)
        
        src_txt_path = os.path.join(labels_dir, f"{name_part}.txt")
        dst_txt_path = os.path.join(labels_dir, new_txt_name)

        # 避免新舊檔名完全一樣時報錯
        if src_img_path == dst_img_path:
            continue

        try:
            # 1. 改名圖片
            os.rename(src_img_path, dst_img_path)
            
            # 2. 改名對應的 Label (如果有找到的話)
            if os.path.exists(src_txt_path):
                os.rename(src_txt_path, dst_txt_path)
                print(f"已改名: {filename} -> {new_img_name} (含標註檔)")
            else:
                print(f"已改名: {filename} -> {new_img_name} (無標註檔)")
            
            count += 1
            
        except Exception as e:
            print(f"處理 {filename} 時發生錯誤: {e}")

    print(f"\n完成！共處理 {count} 組檔案。")

if __name__ == '__main__':
    # 建議先備份一份資料再執行，以免改錯無法復原
    batch_rename_yolo_pairs()